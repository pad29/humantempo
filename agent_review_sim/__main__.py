"""Run a scenario and write its report as JSON."""

import argparse
import json
from pathlib import Path

from .metrics import summarize
from .scenario import load_scenario
from .simulation import Simulation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path, help="path to a version 1 JSON scenario")
    parser.add_argument("--order", help="run only this named dispatch order")
    parser.add_argument("--delivery", choices=("immediate", "batching"), default="batching")
    parser.add_argument("--trace", action="store_true", help="include the event trace for each run")
    args = parser.parse_args()
    try:
        scenario = load_scenario(args.scenario)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.order is not None and args.order not in scenario.dispatch_orders:
        choices = ", ".join(scenario.dispatch_orders)
        parser.error(f"unknown dispatch order {args.order!r}. Choose from {choices}.")

    runs = {}
    for name in scenario.dispatch_orders if args.order is None else (args.order,):
        events = Simulation(scenario, name, args.delivery).run()
        run = {"metrics": summarize(scenario, events)}
        if args.trace:
            run["events"] = events
        runs[name] = run
    report = {
        "schema_version": 1,
        "scenario": scenario.id,
        "time_unit": scenario.time_unit,
        "horizon": scenario.horizon,
        "delivery": args.delivery,
        "runs": runs,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
