"""Select dispatch plans on forecast draws and evaluate them on fresh draws."""

import argparse
import gzip
import json
from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from .pilot import run_policy_set
from .planning import Score, candidate_plans, choose_plan, score_plan
from .scenario import Scenario, load_scenario
from .simulation import DispatchPlan
from .study import with_windows
from .study_metrics import guarded_gain, qualifies, study_outcomes, summarize_outcomes
from .uncertainty import draw_durations, realize, seconds

POLICIES = ("batching", "point_forecast", "duration_aware")
CONTRASTS = (("duration_aware", "batching"), ("duration_aware", "point_forecast"))


@dataclass(frozen=True)
class DurationStudy:
    manifest: dict
    main: dict
    timing: dict
    settings: dict[str, tuple[Scenario, float]]
    input_hashes: dict[str, str]

    def seeds(self, phase: str) -> range:
        start = self.manifest[f"first_{phase}_seed"]
        return range(start, start + self.manifest[f"{phase}_draws"])

    def duration_vector(self, scenario: Scenario, transfer: float, seed: int) -> dict[str, int]:
        draws = draw_durations(scenario, {
            "seed": seed,
            "spread_transfer": transfer,
            "stage_archetypes": self.main["stage_archetypes"],
        }, self.timing)
        return {stage_id: draw["realized_seconds"] for stage_id, draw in draws.items()}

    @property
    def order(self) -> str:
        return self.main["baseline_order"]

    @property
    def bounds(self) -> tuple[int, ...]:
        return tuple(value * 60 for value in self.main["defer_until_minutes"])

    @property
    def contrasts(self) -> tuple[tuple[str, str], ...]:
        return CONTRASTS


def read_study(manifest: Path) -> DurationStudy:
    input_hashes = {}

    def fingerprint(label: str, path: Path) -> str:
        content = path.read_text(encoding="utf-8-sig")
        input_hashes[label] = sha256(content.encode("utf-8")).hexdigest()
        return content

    data = json.loads(fingerprint("manifest", manifest))
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("duration study schema_version must be 1")
    for phase in ("forecast", "evaluation"):
        start, draws = data[f"first_{phase}_seed"], data[f"{phase}_draws"]
        if type(start) is not int or type(draws) is not int or draws < 1:
            raise ValueError(f"{phase} requires an integer starting seed and positive draw count")

    main_path = manifest.parent / data["main_study"]
    main = json.loads(fingerprint("main_study", main_path))
    timing = json.loads(fingerprint("trace_summary", main_path.parent / main["trace_summary"]))
    settings = {}
    for workload, source in main["workloads"].items():
        path = main_path.parent / source
        fingerprint(f"workload:{workload}", path)
        scenario = seconds(load_scenario(path))
        for capacity, minutes in main["window_minutes"].items():
            offered = with_windows(scenario, minutes)
            for level, transfer in main["spread_transfer"].items():
                settings[f"{workload}-{capacity}-{level}"] = (offered, transfer)

    study = DurationStudy(data, main, timing, settings, input_hashes)
    forecast, evaluation = study.seeds("forecast"), study.seeds("evaluation")
    main_start = main["first_evaluation_seed"]
    main_seeds = range(main_start, main_start + main["replicates"])
    seed_ranges = sorted((forecast, evaluation, main_seeds), key=lambda seeds: seeds.start)
    if any(left.stop > right.start for left, right in zip(seed_ranges, seed_ranges[1:])):
        raise ValueError("forecast, evaluation and main-study seeds must be disjoint")
    return study


def forecast_score(draws: list[Scenario], order: str, plan: DispatchPlan | None) -> Score:
    accepted = negative_switches = longest_gap = 0
    for draw in draws:
        goals, switches, gap = score_plan(draw, order, plan)
        accepted += goals
        negative_switches += switches
        longest_gap += gap
    return accepted, negative_switches, longest_gap


def mean_score(score: Score, count: int) -> dict:
    return {
        "goals_accepted": score[0] / count,
        "switches": -score[1] / count,
        "longest_full_gap_minutes": score[2] / (count * 60),
    }


def describe_plan(plan: DispatchPlan | None) -> dict | None:
    if plan is None:
        return None
    return {"priority": list(plan.priority), "not_before": plan.not_before}


def select_plans(study: DurationStudy, progress: Callable[[str], None] | None = None) -> dict:
    settings = {}
    seeds = study.seeds("forecast")
    for setting, (scenario, transfer) in study.settings.items():
        point = choose_plan(scenario, study.order, study.bounds)
        draws = [realize(scenario, study.duration_vector(scenario, transfer, seed)) for seed in seeds]
        plans = list(candidate_plans(scenario, study.order, study.bounds))
        scores = [forecast_score(draws, study.order, plan) for plan in plans]
        winner = max(range(len(plans)), key=scores.__getitem__)
        settings[setting] = {
            "candidates_evaluated": len(plans),
            "point_forecast_on_medians": mean_score(point.score, 1),
            **{
                policy: {
                    "candidate_index": index,
                    "plan": describe_plan(plans[index]),
                    "forecast_score": mean_score(scores[index], len(seeds)),
                }
                for policy, index in zip(POLICIES, (0, plans.index(point.plan), winner))
            },
        }
        if progress is not None:
            progress(f"Selected {setting}: candidate {winner} of {len(plans)} (zero-based).")
    return {
        "schema_version": 1,
        "experiment": study.manifest["id"],
        "input_sha256": study.input_hashes,
        "first_forecast_seed": seeds.start,
        "last_forecast_seed": seeds.stop - 1,
        "forecast_draws_per_condition": len(seeds),
        "settings": settings,
    }


def evaluate(
    study: DurationStudy, selections: dict, write_row: Callable[[dict], None]
) -> dict:
    forecast_seeds = study.seeds("forecast")
    if (
        selections["schema_version"] != 1
        or selections["experiment"] != study.manifest["id"]
        or selections["input_sha256"] != study.input_hashes
        or selections["settings"].keys() != study.settings.keys()
        or selections["first_forecast_seed"] != forecast_seeds.start
        or selections["last_forecast_seed"] != forecast_seeds.stop - 1
        or selections["forecast_draws_per_condition"] != len(forecast_seeds)
    ):
        raise ValueError("saved selections must match the experiment and its input files")

    plans = {}
    for setting, (scenario, _) in study.settings.items():
        candidates = list(candidate_plans(scenario, study.order, study.bounds))
        policies = []
        for policy in POLICIES:
            record = selections["settings"][setting][policy]
            index = record["candidate_index"]
            if type(index) is not int or not 0 <= index < len(candidates):
                raise ValueError(f"invalid candidate index for {setting} {policy}")
            plan = candidates[index]
            if record["plan"] != describe_plan(plan) or (policy == "batching" and index != 0):
                raise ValueError(f"saved plan does not match candidate for {setting} {policy}")
            policies.append((policy, "batching", plan))
        plans[setting] = tuple(policies)

    seeds = study.seeds("evaluation")
    clock = tuple(value * 60 for value in study.main["activity_clock_minutes"])
    lengths = study.main["activity_durations_minutes"]
    activity = study.main["meaningful_activity_minutes"]
    reduction = study.main["meaningful_switch_reduction"]
    settings = {}
    for setting, (scenario, transfer) in study.settings.items():
        pairs = []
        example_keys = {
            (policy, reference): reference if policy == "duration_aware" else f"{policy}_minus_{reference}"
            for policy, reference in study.contrasts
        }
        examples = {key: {} for key in example_keys.values()}
        for seed in seeds:
            durations = study.duration_vector(scenario, transfer, seed)
            actual = realize(scenario, durations)
            runs = run_policy_set(actual, study.order, plans[setting])
            pair = {
                policy: study_outcomes(run, len(actual.tasks), actual.horizon, clock, lengths)
                for policy, run in runs.items()
            }
            pairs.append(pair)
            write_row({
                "setting": setting, "seed": seed, "realized_stage_seconds": durations,
                "outcomes": pair, "runs": runs,
            })
            for policy, reference in study.contrasts:
                current, previous = pair[policy], pair[reference]
                delta = current["switches"] - previous["switches"]
                contrast_examples = examples[example_keys[policy, reference]]
                if delta <= -reduction and qualifies(current, previous):
                    contrast_examples.setdefault("guarded_switch_reduction", seed)
                if delta > 0:
                    contrast_examples.setdefault("switch_increase", seed)
                if current["goals_accepted"] < previous["goals_accepted"]:
                    contrast_examples.setdefault("fewer_goals_accepted", seed)
        settings[setting] = {
            **summarize_outcomes(pairs, POLICIES, study.contrasts),
            "meaningful_gain": {
                f"{policy}_minus_{reference}": guarded_gain(pairs, policy, reference, activity, reduction)
                for policy, reference in study.contrasts
            },
            "example_seeds": examples,
        }
    return {
        "schema_version": 1,
        "experiment": study.manifest["id"],
        "trace_shard_sha256": study.timing["shard_sha256"],
        "trace_time_unit": "second",
        "first_evaluation_seed": seeds.start,
        "last_evaluation_seed": seeds.stop - 1,
        "policy_runs": len(settings) * len(seeds) * len(POLICIES),
        "settings": settings,
    }


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def run_cli(read_config: Callable[[Path], DurationStudy], description: str) -> None:
    parser = argparse.ArgumentParser(description=description)
    commands = parser.add_subparsers(dest="phase", required=True)
    for phase in ("select", "evaluate"):
        command = commands.add_parser(phase)
        command.add_argument("manifest", type=Path)
        command.add_argument("--output", type=Path, required=True)
        if phase == "evaluate":
            command.add_argument("--selections", type=Path, required=True)
    args = parser.parse_args()
    try:
        study = read_config(args.manifest)
        if args.phase == "select":
            args.output.parent.mkdir(parents=True, exist_ok=True)
            selections = select_plans(study, lambda message: print(message, flush=True))
            with TemporaryDirectory(dir=args.output.parent) as temp:
                path = Path(temp) / args.output.name
                write_json(path, selections)
                path.replace(args.output)
            print(f"Saved selections to {args.output}.")
        else:
            content = args.selections.read_text(encoding="utf-8-sig")
            selections = json.loads(content)
            args.output.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=args.output) as temp:
                trace = Path(temp) / "runs.jsonl.gz"
                summary = Path(temp) / "summary.json"
                with trace.open("wb") as raw, gzip.GzipFile(
                    filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=6
                ) as stream:
                    def write_row(row: dict) -> None:
                        stream.write((json.dumps(row, separators=(",", ":")) + "\n").encode("utf-8"))

                    results = evaluate(study, selections, write_row)
                results["selections_sha256"] = sha256(content.encode("utf-8")).hexdigest()
                write_json(summary, results)
                trace.replace(args.output / trace.name)
                summary.replace(args.output / summary.name)
            print(f"Wrote {results['policy_runs']} evaluation runs.")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))


def main() -> None:
    run_cli(read_study, __doc__)


if __name__ == "__main__":
    main()
