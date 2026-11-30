"""Run the matched shared-allowance reservation experiment."""

import argparse
import gzip
import json
from collections.abc import Callable
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory

from .pilot import run_policy
from .quota import QuotaConfig
from .scenario import Scenario, load_scenario
from .simulation import DispatchPlan
from .study import with_windows
from .study_metrics import study_outcomes, summarize_outcomes
from .uncertainty import draw_durations, realize, seconds

POLICIES = ("reserve_off", "reserve_on")


def quota_outcomes(scenario: Scenario, run: dict, first_reset: int) -> dict:
    blocked_reviews = set()
    served = set()
    started = {}
    finished = {}
    holds = {}
    waits = {"review_reserve": 0, "insufficient_balance": 0}
    worker_units = review_units = 0
    for event in run["events"]:
        time = event["time"]
        match event["kind"]:
            case "quota_charged":
                if "stage_id" in event:
                    worker_units += event["units"]
                else:
                    review_units += event["units"]
            case "review_quota_blocked":
                blocked_reviews.add((event["review_id"], event["window_id"]))
            case "review_started":
                served.add((event["review_id"], event["window_id"]))
            case "stage_started":
                started[event["stage_id"]] = time
            case "stage_completed":
                finished[event["stage_id"]] = time
            case "stage_quota_wait_started":
                holds[event["stage_id"], event["reason"]] = time
            case "stage_quota_wait_ended":
                reason = event["reason"]
                waits[reason] += time - holds.pop((event["stage_id"], reason))

    missed = blocked_reviews - served
    return {
        "quota_blocked_review_opportunities": len(blocked_reviews),
        "quota_blocked_windows": len({window for _, window in blocked_reviews}),
        "quota_missed_review_opportunities": len(missed),
        "quota_missed_windows": len({window for _, window in missed}),
        "stage_quota_wait_minutes": sum(waits.values()) / 60,
        "stage_reserve_wait_minutes": waits["review_reserve"] / 60,
        "stage_insufficient_balance_wait_minutes": waits["insufficient_balance"] / 60,
        "stages_started_before_reset": sum(time < first_reset for time in started.values()),
        "stages_completed_before_reset": sum(time < first_reset for time in finished.values()),
        "stages_completed": len(finished),
        "worker_quota_units": worker_units,
        "review_quota_units": review_units,
        **{f"stage_start_capped_minutes_{stage.id}": started.get(stage.id, scenario.horizon) / 60
           for stage in scenario.stages},
    }


def write_study(manifest: Path, write_row: Callable[[dict], None]) -> dict:
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("quota study schema_version must be 1")
    first_seed, count = data["first_evaluation_seed"], data["replicates"]
    if type(first_seed) is not int or type(count) is not int or count < 1:
        raise ValueError("quota study requires an integer starting seed and positive replicate count")
    reset_minutes = data["reset_minutes"]
    if not reset_minutes or any(type(time) is not int for time in reset_minutes):
        raise ValueError("quota study requires at least one integer reset minute")
    resets = tuple(time * 60 for time in reset_minutes)
    main_path = manifest.parent / data["main_study"]
    main = json.loads(main_path.read_text(encoding="utf-8-sig"))
    timing_path = main_path.parent / main["trace_summary"]
    timing = json.loads(timing_path.read_text(encoding="utf-8-sig"))
    workload = load_scenario(main_path.parent / main["workloads"][data["workload"]])
    forecast = with_windows(seconds(workload), main["window_minutes"][data["review_capacity"]])
    transfer = main["spread_transfer"][data["duration_level"]]
    order = main["baseline_order"]
    plan = DispatchPlan(tuple(data["dispatch_priority"]))
    clock = tuple(time * 60 for time in main["activity_clock_minutes"])

    accounts = {
        name: QuotaConfig(capacity, resets, data["worker_costs"], data["review_costs"])
        for name, capacity in data["allowance"].items()
    }
    pairs = {name: [] for name in accounts}
    examples = {name: {} for name in accounts}
    for seed in range(first_seed, first_seed + count):
        draws = draw_durations(forecast, {
            "seed": seed, "spread_transfer": transfer, "stage_archetypes": main["stage_archetypes"],
        }, timing)
        durations = {stage_id: draw["realized_seconds"] for stage_id, draw in draws.items()}
        actual = realize(forecast, durations)
        settings = {}
        for name, account in accounts.items():
            runs = {
                policy: run_policy(actual, order, "batching", plan,
                                   quota=replace(account, reserve_for_reviews=enabled))
                for policy, enabled in zip(POLICIES, (False, True))
            }
            pair = {
                policy: {
                    **study_outcomes(run, len(actual.tasks), actual.horizon, clock,
                                     main["activity_durations_minutes"]),
                    **quota_outcomes(actual, run, resets[0]),
                }
                for policy, run in runs.items()
            }
            off, on = (pair[policy] for policy in POLICIES)
            if on["quota_missed_windows"] < off["quota_missed_windows"]:
                examples[name].setdefault("fewer_quota_missed_windows", seed)
            if on["stages_completed_before_reset"] < off["stages_completed_before_reset"]:
                examples[name].setdefault("fewer_stages_completed_before_reset", seed)
            if on["goals_accepted"] < off["goals_accepted"]:
                examples[name].setdefault("fewer_goals_accepted", seed)
            pairs[name].append(pair)
            settings[name] = {"outcomes": pair, "runs": runs}
        write_row({"seed": seed, "realized_stage_seconds": durations, "allowances": settings})

    return {
        "schema_version": 1,
        "experiment": data["id"],
        "scenario": forecast.id,
        "trace_time_unit": "second",
        "trace_shard_sha256": timing["shard_sha256"],
        "first_evaluation_seed": first_seed,
        "last_evaluation_seed": first_seed + count - 1,
        "dispatch_plan": asdict(plan),
        "policy_runs": len(accounts) * count * len(POLICIES),
        "allowances": {
            name: {
                "quota": asdict(account),
                **summarize_outcomes(pairs[name], POLICIES, (("reserve_on", "reserve_off"),)),
                "example_seeds": examples[name],
            }
            for name, account in accounts.items()
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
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
    print(f"Wrote {report['policy_runs']} quota policy runs.")


if __name__ == "__main__":
    main()
