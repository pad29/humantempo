"""Execute the frozen CHI factorial study, stress cases, and hindsight checks."""

import argparse
import gzip
import json
from collections.abc import Callable
from dataclasses import asdict, replace
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from .metrics import summarize
from .pilot import describe_search, run_policies
from .planning import candidate_plans, choose_plan
from .scenario import Scenario, load_scenario, validate
from .simulation import Simulation
from .study_metrics import qualifies, study_outcomes, summarize_pairs
from .uncertainty import draw_durations, realize, seconds


def with_windows(scenario: Scenario, minutes: int, missed: tuple[str, ...] = ()) -> Scenario:
    if type(minutes) is not int or minutes <= 0:
        raise ValueError("window capacity must be a positive integer number of minutes")
    if set(missed) - {window.id for window in scenario.windows}:
        raise ValueError("missed windows must name offered windows")
    result = replace(scenario, windows=tuple(
        replace(window, end=window.start + minutes * 60, missed=window.id in missed)
        for window in scenario.windows
    ))
    validate(result)
    return result


def hindsight(scenario: Scenario, order: str, bounds: tuple[int, ...], reference: dict) -> dict:
    best_switches = reference["switch_count"]
    best_plan = None
    qualifying = evaluated = 0
    for plan in candidate_plans(scenario, order, bounds):
        metrics = summarize(scenario, Simulation(scenario, order, "batching", plan=plan).run())
        evaluated += 1
        if (
            metrics["accepted_at"].keys() == reference["accepted_at"].keys()
            and metrics["review_time"] <= reference["review_time"]
            and metrics["worker_time"] <= reference["worker_time"]
        ):
            qualifying += 1
            if metrics["switch_count"] < best_switches:
                best_switches = metrics["switch_count"]
                best_plan = plan
    return {
        "status": "exhaustive_candidate_set",
        "accepted_goal_ids": sorted(reference["accepted_at"]),
        "candidates_evaluated": evaluated,
        "candidates_meeting_guardrails": qualifying,
        "batching_switches": reference["switch_count"],
        "lowest_switches": best_switches,
        "reduction_bound_vs_batching": reference["switch_count"] - best_switches,
        "plan": None if best_plan is None else asdict(best_plan),
    }


def write_study(manifest: Path, write_row: Callable[[dict], None]) -> dict:
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("study schema_version must be 1")
    replicates = data["replicates"]
    first_seed = data["first_evaluation_seed"]
    hindsight_draws = data["hindsight_draws_per_cell"]
    if type(replicates) is not int or replicates < 1 or type(first_seed) is not int:
        raise ValueError("study requires a positive replicate count and integer seed")
    if type(hindsight_draws) is not int or not 0 <= hindsight_draws <= replicates:
        raise ValueError("hindsight draw count must be within the evaluation sample")

    workloads = {
        name: seconds(load_scenario(manifest.parent / source))
        for name, source in data["workloads"].items()
    }
    timing = json.loads((manifest.parent / data["trace_summary"]).read_text(encoding="utf-8-sig"))
    baseline = data["baseline_order"]
    bounds = tuple(value * 60 for value in data["defer_until_minutes"])
    clock = tuple(value * 60 for value in data["activity_clock_minutes"])
    lengths = data["activity_durations_minutes"]
    activity = data["meaningful_activity_minutes"]
    reduction = data["meaningful_switch_reduction"]
    if activity not in lengths:
        raise ValueError("the meaningful activity duration must be in the fit outcomes")

    # Select every offered-calendar plan before the evaluation loop sees any durations.
    forecasts = {
        (workload, capacity): with_windows(scenario, minutes)
        for workload, scenario in workloads.items()
        for capacity, minutes in data["window_minutes"].items()
    }
    selections = {
        key: choose_plan(forecast, baseline, bounds) for key, forecast in forecasts.items()
    }
    stress_forecasts = {}
    for case in data["stress_cases"]:
        offered = with_windows(workloads[case["workload"]], case["window_minutes"])
        realized = with_windows(offered, case["window_minutes"], tuple(case["missed_windows"]))
        stress_forecasts[case["id"]] = (realized, choose_plan(offered, baseline, bounds))

    settings = {}
    examples = {}
    hindsight_results = []
    for (workload, capacity), duration_level in product(forecasts, data["spread_transfer"]):
        setting = f"{workload}-{capacity}-{duration_level}"
        forecast = forecasts[workload, capacity]
        selection = selections[workload, capacity]
        transfer = data["spread_transfer"][duration_level]
        pairs = []
        for index in range(replicates):
            seed = first_seed + index
            draws = draw_durations(forecast, {
                "seed": seed, "spread_transfer": transfer, "stage_archetypes": data["stage_archetypes"],
            }, timing)
            durations = {stage_id: draw["realized_seconds"] for stage_id, draw in draws.items()}
            actual = realize(forecast, durations)
            runs = run_policies(actual, baseline, selection.plan)
            row = {"phase": "main", "setting": setting, "seed": seed,
                   "realized_stage_seconds": durations, "runs": runs}
            write_row(row)
            pair = {
                policy: study_outcomes(run, len(actual.tasks), actual.horizon, clock, lengths)
                for policy, run in runs.items()
            }
            pairs.append(pair)

            opt, batch = pair["optimized"], pair["batching"]
            example = {"setting": setting, "seed": seed}
            if qualifies(opt, batch) and batch["switches"] - opt["switches"] >= reduction:
                examples.setdefault("guarded_switch_reduction", example)
            if opt["goals_accepted"] < batch["goals_accepted"]:
                examples.setdefault("fewer_goals_accepted", example)
            if opt["switches"] > batch["switches"]:
                examples.setdefault("more_switches", example)
            if opt["longest_pending_gap_minutes"] < batch["longest_pending_gap_minutes"]:
                examples.setdefault("shorter_pending_gap", example)

            if index < hindsight_draws:
                bound = hindsight(actual, baseline, bounds, runs["batching"]["metrics"])
                hindsight_results.append({"setting": setting, "seed": seed, **bound})
        settings[setting] = {
            "workload": workload,
            "capacity": capacity,
            "duration_level": duration_level,
            "spread_transfer": transfer,
            "review_window_minutes": data["window_minutes"][capacity],
            "search": describe_search(selection),
            **summarize_pairs(pairs, activity, reduction),
        }

    stress = {}
    for setting, (actual, selection) in stress_forecasts.items():
        runs = run_policies(actual, baseline, selection.plan)
        write_row({
            "phase": "stress", "setting": setting, "seed": None,
            "realized_stage_seconds": {stage.id: stage.duration for stage in actual.stages},
            "runs": runs,
        })
        stress[setting] = {
            "search": describe_search(selection),
            "policy_outcomes": {
                policy: study_outcomes(run, len(actual.tasks), actual.horizon, clock, lengths)
                for policy, run in runs.items()
            },
            "accepted_goal_ids": {
                policy: sorted(run["metrics"]["accepted_at"]) for policy, run in runs.items()
            },
        }
    limiting = next(
        ({"outcome": key, **examples[key]} for key in (
            "fewer_goals_accepted", "more_switches", "shorter_pending_gap"
        ) if key in examples),
        None,
    )
    return {
        "schema_version": 1,
        "experiment": data["id"],
        "trace_shard_sha256": timing["shard_sha256"],
        "trace_time_unit": "second",
        "first_evaluation_seed": first_seed,
        "last_evaluation_seed": first_seed + replicates - 1,
        "settings": settings,
        "main_policy_runs": len(settings) * replicates * 3,
        "stress_policy_runs": len(stress) * 3,
        "stress": stress,
        "hindsight": hindsight_results,
        "example_traces": {
            "improvement": examples.get("guarded_switch_reduction"),
            "limiting": limiting,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="output directory")
    args = parser.parse_args()
    try:
        args.output.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=args.output) as temp:
            trace = Path(temp) / "runs.jsonl.gz"
            summary = Path(temp) / "summary.json"
            with trace.open("wb") as raw, gzip.GzipFile(
                filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=6
            ) as stream:
                def write_row(row: dict) -> None:
                    stream.write((json.dumps(row, separators=(",", ":")) + "\n").encode("utf-8"))

                report = write_study(args.manifest, write_row)
            summary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
            trace.replace(args.output / trace.name)
            summary.replace(args.output / summary.name)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(f"Wrote {report['main_policy_runs']} main and {report['stress_policy_runs']} stress runs.")


if __name__ == "__main__":
    main()
