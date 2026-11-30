"""Compute study outcomes from the event trace."""

from .scenario import Scenario
from .simulation import Event

Interval = tuple[int, int]


def merge_intervals(intervals: list[Interval]) -> list[Interval]:
    merged: list[Interval] = []
    for start, end in sorted(intervals):
        if start == end:
            continue
        if merged and start <= merged[-1][1]:
            prior_start, prior_end = merged[-1]
            merged[-1] = (prior_start, max(prior_end, end))
        else:
            merged.append((start, end))
    return merged


def longest_gap(reviews: list[Interval], end: int) -> int:
    previous = longest = 0
    for start, stop in reviews:
        if start >= end:
            break
        longest = max(longest, start - previous)
        previous = min(stop, end)
    return max(longest, end - previous)


def review_metrics(reviews: list[Interval], horizon: int, pending_end: int) -> dict:
    active = merge_intervals(reviews)
    return {
        "review_intervals": reviews,
        "switch_count": sum(0 < time < horizon for interval in active for time in interval),
        "review_time": sum(end - start for start, end in active),
        "longest_gap": longest_gap(active, horizon),
        "longest_gap_pending": longest_gap(active, pending_end),
    }


def summarize(scenario: Scenario, events: list[Event]) -> dict:
    horizon = scenario.horizon
    review_starts = {}
    reviews = []
    stage_starts = {}
    worker_time = 0
    holds = {}
    waits = {task.id: [] for task in scenario.tasks}
    accepted = {}
    missed_windows = []

    for event in events:
        time = event["time"]
        match event["kind"]:
            case "stage_started":
                stage_starts[event["stage_id"]] = time
            case "stage_completed":
                worker_time += time - stage_starts.pop(event["stage_id"])
            case "review_started":
                review_starts[event["review_id"]] = time
            case "review_completed":
                reviews.append((review_starts.pop(event["review_id"]), time))
            case "task_held":
                holds[event["task_id"], event["review_id"]] = time
            case "task_resumed" | "task_accepted":
                task_id = event["task_id"]
                start = holds.pop((task_id, event["review_id"]))
                waits[task_id].append((start, time))
                if event["kind"] == "task_accepted":
                    accepted[task_id] = time
            case "window_opened" if event["missed"]:
                missed_windows.append(event["window_id"])

    for (task_id, _), start in holds.items():
        waits[task_id].append((start, horizon))
    wait_by_task = {
        task_id: sum(end - start for start, end in merge_intervals(intervals))
        for task_id, intervals in waits.items()
    }
    all_accepted_at = max(accepted.values()) if len(accepted) == len(scenario.tasks) else None
    pending_end = horizon if all_accepted_at is None else all_accepted_at
    return {
        **review_metrics(reviews, horizon, pending_end),
        "human_input_wait": sum(wait_by_task.values()),
        "human_input_wait_by_task": wait_by_task,
        "worker_time": worker_time + sum(horizon - start for start in stage_starts.values()),
        "accepted_at": accepted,
        "all_accepted_at": all_accepted_at,
        "unfinished_tasks": [task.id for task in scenario.tasks if task.id not in accepted],
        "missed_windows": missed_windows,
    }
