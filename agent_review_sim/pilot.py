"""Run the matched three-policy pilot and save its metrics and event traces."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from .metrics import summarize
from .planning import PlanSearch, choose_plan
from .quota import QuotaConfig
from .scenario import Scenario, load_scenario
from .simulation import Delivery, DispatchPlan, Simulation
from .uncertainty import draw_durations, realize, seconds


def run_policies(scenario: Scenario, baseline_order: str, optimized_plan: DispatchPlan | None) -> dict:
    return run_policy_set(scenario, baseline_order, (
        ("immediate", "immediate", None),
        ("batching", "batching", None),
        ("optimized", "batching", optimized_plan),
    ))


def run_policy_set(scenario: Scenario, baseline_order: str, policies: tuple) -> dict:
    return {
        policy: run_policy(scenario, baseline_order, delivery, plan)
        for policy, delivery, plan in policies
    }


def run_policy(
    scenario: Scenario, order: str, delivery: Delivery, plan: DispatchPlan | None,
    *, quota: QuotaConfig | None = None,
) -> dict:
    events = Simulation(scenario, order, delivery, plan=plan, quota=quota).run()
    return {
        "delivery": delivery,
        "off_window_deliveries": sum(
            event["kind"] == "review_delivered" and not event["in_window"] for event in events
        ),
        "metrics": summarize(scenario, events),
        "events": events,
    }


def describe_search(selection: PlanSearch) -> dict:
    accepted, negative_switches, longest_gap = selection.score
    return {
        "candidates_evaluated": selection.candidates_evaluated,
        "dispatch": "ready-first" if selection.plan is None else "fixed-priority",
        "plan": asdict(selection.plan) if selection.plan is not None else None,
        "forecast_score": {
            "accepted_tasks": accepted,
            "switch_count": -negative_switches,
            "longest_gap": longest_gap,
        },
    }


def compare_policies(
    forecast: Scenario,
    baseline_order: str,
    defer_until: tuple[int, ...],
    *,
    realized_durations: dict[str, int] | None = None,
) -> dict:
    selection = choose_plan(forecast, baseline_order, defer_until)
    scenario = forecast if realized_durations is None else realize(forecast, realized_durations)
    return {
        "time_unit": scenario.time_unit,
        "horizon": scenario.horizon,
        "baseline_stage_order": scenario.dispatch_orders[baseline_order],
        "search": describe_search(selection),
        "runs": run_policies(scenario, baseline_order, selection.plan),
    }


def run_experiment(manifest: Path) -> dict:
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    try:
        if type(data["schema_version"]) is not int or data["schema_version"] != 1:
            raise ValueError("pilot schema_version must be 1")
        files = data["scenario_files"]
        if not isinstance(files, list) or not files:
            raise ValueError("scenario_files must be a nonempty array of scenario paths")
        baseline = data["baseline_order"]
        deferrals = data["defer_until"]
        if not isinstance(deferrals, list) or any(type(time) is not int for time in deferrals):
            raise ValueError("defer_until must be an array of integer start times")

        settings = data.get("duration_uncertainty")
        timing = None
        if settings is not None:
            timing_path = manifest.parent / settings["trace_summary"]
            timing = json.loads(timing_path.read_text(encoding="utf-8-sig"))

        outcomes = {}
        for filename in files:
            scenario = load_scenario(manifest.parent / filename)
            if baseline not in scenario.dispatch_orders:
                raise ValueError(f"{scenario.id} has no baseline order {baseline!r}")
            if scenario.id in outcomes:
                raise ValueError(f"duplicate scenario ID {scenario.id!r}")
            outcome = {"scenario_file": filename}
            if settings is None:
                outcome.update(compare_policies(scenario, baseline, tuple(deferrals)))
            else:
                scale = 60 if scenario.time_unit == "minute" else 1
                forecast = seconds(scenario)
                draws = draw_durations(forecast, settings, timing)
                actual = {stage_id: draw["realized_seconds"] for stage_id, draw in draws.items()}
                planned_bounds = tuple(time * scale for time in deferrals)
                outcome["duration_draws"] = draws
                outcome["defer_until_seconds"] = planned_bounds
                outcome.update(compare_policies(forecast, baseline, planned_bounds, realized_durations=actual))
            outcomes[scenario.id] = outcome
        report = {
            "schema_version": 1,
            "experiment": data["id"],
            "forecast": "fixed durations equal the point forecast",
            "objective_in_priority_order": [
                "maximize accepted tasks by the horizon",
                "minimize switch count",
                "maximize full-horizon longest review-free gap",
            ],
            "defer_until": deferrals,
            "scenarios": outcomes,
        }
        if settings is not None:
            report["forecast"] = "the pilot's point forecasts, with one shared realized duration draw per stage"
            report["duration_uncertainty"] = {
                "seed": settings["seed"],
                "spread_transfer": settings["spread_transfer"],
                "trace_summary": settings["trace_summary"],
                "trace_shard_sha256": timing["shard_sha256"],
            }
        return report
    except (KeyError, TypeError) as error:
        raise ValueError(f"invalid pilot manifest ({error})") from error


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="path to the experiment manifest")
    parser.add_argument("--output", type=Path, help="write JSON to this path")
    args = parser.parse_args()
    try:
        report = json.dumps(run_experiment(args.manifest), indent=2) + "\n"
        if args.output is None:
            print(report, end="")
        else:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(report, encoding="utf-8", newline="\n")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
