"""Adapt the study's scenarios and matched runs for the browser comparison."""

from dataclasses import asdict, replace
from pathlib import Path

from .pilot import compare_policies
from .scenario import Scenario, validate


FIXTURE = Path(__file__).resolve().parents[1] / "scenarios/humantempo-browser.json"


def scenario_inputs(scenario):
    return {
        "windows": [[w.start, w.end] for w in scenario.windows],
        "durations": {stage.id: stage.duration for stage in scenario.stages},
        "review_duration": scenario.reviews[0].duration,
    }


def edited_scenario(base: Scenario, inputs):
    if not isinstance(inputs, dict) or inputs.keys() != {"windows", "durations", "review_duration"}:
        raise ValueError("Supply the review windows, task durations, and review time.")
    windows, durations, review_duration = (inputs[key] for key in ("windows", "durations", "review_duration"))
    if not isinstance(windows, list) or len(windows) != len(base.windows):
        raise ValueError("Each human review window needs a start and end time.")
    previous_end = 0
    for i, window in enumerate(windows, 1):
        if (not isinstance(window, list) or len(window) != 2
                or any(type(value) is not int for value in window)
                or not 0 <= window[0] < window[1] <= base.horizon):
            raise ValueError(f"Window {i} needs whole seconds between 0 and {base.horizon}, with the start before the end.")
        if window[0] < previous_end:
            raise ValueError(f"Window {i} must start at or after the end of window {i - 1}.")
        previous_end = window[1]
    if (not isinstance(durations, dict) or durations.keys() != {s.id for s in base.stages}
            or any(type(value) is not int or not 1 <= value <= base.horizon for value in durations.values())):
        raise ValueError(f"Enter a whole number from 1 to {base.horizon} seconds for each task duration.")
    if type(review_duration) is not int or not 1 <= review_duration <= base.horizon:
        raise ValueError(f"Review time must be a whole number from 1 to {base.horizon} seconds.")
    scenario = replace(base,
                       windows=tuple(replace(w, start=start, end=end) for w, (start, end) in zip(base.windows, windows)),
                       stages=tuple(replace(s, duration=durations[s.id]) for s in base.stages),
                       reviews=tuple(replace(r, duration=review_duration) for r in base.reviews))
    validate(scenario)
    return scenario


def timeline(scenario, events):
    stamps = {(e["kind"], e.get("stage_id", e.get("review_id"))): e["time"] for e in events}
    end = scenario.horizon
    spans = {"windows": [asdict(w) for w in scenario.windows], "work": [], "pending": [], "review": []}
    stages = {stage.id: stage for stage in scenario.stages}
    for event in events:
        if event["kind"] == "stage_started":
            key = event["stage_id"]
            spans["work"].append({"id": key, "task": stages[key].task, "worker": event["worker"],
                                  "start": event["time"], "end": stamps.get(("stage_completed", key), end)})
    for review in scenario.reviews:
        key = review.id
        ready, started = (stamps.get((kind, key)) for kind in ("review_ready", "review_started"))
        if ready is not None and ready != started and ready < end:
            spans["pending"].append({"id": key, "start": ready, "end": end if started is None else started})
        if started is not None:
            spans["review"].append({"id": key, "start": started, "end": stamps.get(("review_completed", key), end)})
    return spans


def matched_runs(scenario):
    comparison = compare_policies(scenario, "baseline", ())
    return {label: comparison["runs"][policy] for label, policy in
            (("batching", "batching"), ("planned", "optimized"))}


def comparison_payload(scenario):
    return {policy: {
        "switches": result["metrics"]["switch_count"],
        "gap": result["metrics"]["longest_gap"],
        "accepted": len(result["metrics"]["accepted_at"]),
        "all_accepted_at": result["metrics"]["all_accepted_at"],
        "review_time": result["metrics"]["review_time"],
        "order": [e["stage_id"] for e in result["events"] if e["kind"] == "stage_started"],
        "timeline": timeline(scenario, result["events"]),
    } for policy, result in matched_runs(scenario).items()}


def example_payload(scenario, task_names, *, title):
    return {
        "title": title,
        "horizon": scenario.horizon, "workers": scenario.workers,
        "tasks": [{"id": task.id, "name": task_names.get(task.id, task.id)} for task in scenario.tasks],
        "stages": [asdict(stage) for stage in scenario.stages],
        "reviews": [{"id": review.id, "tasks": list(review.ready_after),
                     "accepts": [task.id for task in scenario.tasks if task.acceptance_review == review.id]}
                    for review in scenario.reviews],
        "inputs": scenario_inputs(scenario), "comparison": comparison_payload(scenario),
    }
