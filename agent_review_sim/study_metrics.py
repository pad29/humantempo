"""Outcomes and matched Monte Carlo summaries for the controlled study."""

from math import sqrt
from statistics import fmean, stdev

from .metrics import longest_gap, merge_intervals

POLICIES = ("immediate", "batching", "optimized")
CONTRASTS = (("batching", "immediate"), ("optimized", "batching"))


def activity_gap(intervals: list, start: int, end: int) -> int:
    if start >= end:
        return 0
    reviews = merge_intervals([
        (max(left, start) - start, min(right, end) - start)
        for left, right in intervals
        if left < end and right > start
    ])
    return longest_gap(reviews, end - start)


def study_outcomes(run: dict, required: int, horizon: int, activity_clock: tuple, lengths: list) -> dict:
    metrics = run["metrics"]
    accepted = len(metrics["accepted_at"])
    completed_at = metrics["all_accepted_at"]
    pending_end = horizon if completed_at is None else completed_at
    start, end = activity_clock
    intervals = metrics["review_intervals"]
    pending_gap = activity_gap(intervals, start, min(end, pending_end))
    full_gap = activity_gap(intervals, start, end)
    return {
        "switches": metrics["switch_count"],
        "longest_pending_gap_minutes": metrics["longest_gap_pending"] / 60,
        "longest_full_gap_minutes": metrics["longest_gap"] / 60,
        "goals_accepted": accepted,
        "incomplete_run": int(accepted < required),
        "missed_goal_deadlines": required - accepted,
        "review_minutes": metrics["review_time"] / 60,
        "worker_minutes": metrics["worker_time"] / 60,
        "human_input_wait_task_minutes": metrics["human_input_wait"] / 60,
        "completion_capped_minutes": pending_end / 60,
        "completion_if_complete_minutes": None if completed_at is None else completed_at / 60,
        "off_window_deliveries": run["off_window_deliveries"],
        "unattended_windows": len(metrics["missed_windows"]),
        **{f"pending_fit_{length}m": int(pending_gap >= length * 60) for length in lengths},
        **{f"full_fit_{length}m": int(full_gap >= length * 60) for length in lengths},
    }


def distribution(values: list) -> dict:
    if not values:
        return {"n": 0, "mean": None, "sd": None}
    return {
        "n": len(values),
        "mean": fmean(values),
        "sd": stdev(values) if len(values) > 1 else None,
    }


def paired_difference(pairs: list, policy: str, reference: str, key: str) -> dict:
    values = [
        row[policy][key] - row[reference][key] for row in pairs
        if row[policy][key] is not None and row[reference][key] is not None
    ]
    result = distribution(values)
    mean, sd = result["mean"], result["sd"]
    margin = 1.96 * sd / sqrt(result["n"]) if sd is not None else None
    result.update(
        mc95=None if margin is None else [mean - margin, mean + margin],
        decreased=sum(value < 0 for value in values),
        tied=sum(value == 0 for value in values),
        increased=sum(value > 0 for value in values),
    )
    return result


def qualifies(optimized: dict, batching: dict) -> bool:
    return (
        optimized["incomplete_run"] == batching["incomplete_run"] == 0
        and optimized["review_minutes"] == batching["review_minutes"]
        and optimized["worker_minutes"] <= batching["worker_minutes"]
    )


def guarded_gain(
    pairs: list, policy: str, reference: str, activity_minutes: int, switch_reduction: int
) -> dict:
    fit_key = f"pending_fit_{activity_minutes}m"
    qualified = [
        (row[policy], row[reference]) for row in pairs
        if qualifies(row[policy], row[reference])
    ]
    gains = [
        (
            batching["switches"] - opt["switches"] >= switch_reduction,
            opt[fit_key] > batching[fit_key],
        )
        for opt, batching in qualified
    ]
    counts = {
        "switch_reduction": sum(switches for switches, _ in gains),
        "new_pending_activity_fit": sum(fit for _, fit in gains),
        "either": sum(switches or fit for switches, fit in gains),
    }
    return {
        "qualified_pairs": len(qualified),
        "counts": counts,
        "fraction_of_all": {key: count / len(pairs) for key, count in counts.items()},
        "fraction_of_qualified": {
            key: count / len(qualified) if qualified else None for key, count in counts.items()
        },
    }


def summarize_outcomes(pairs: list, policies: tuple, contrasts: tuple) -> dict:
    keys = pairs[0][policies[0]].keys()
    return {
        "replicates": len(pairs),
        "policy_means": {
            policy: {
                key: distribution([row[policy][key] for row in pairs if row[policy][key] is not None])
                for key in keys
            }
            for policy in policies
        },
        "paired_differences": {
            f"{policy}_minus_{reference}": {
                key: paired_difference(pairs, policy, reference, key) for key in keys
            }
            for policy, reference in contrasts
        },
    }


def summarize_pairs(pairs: list, activity_minutes: int, switch_reduction: int) -> dict:
    return {
        **summarize_outcomes(pairs, POLICIES, CONTRASTS),
        "meaningful_gain": guarded_gain(pairs, "optimized", "batching", activity_minutes, switch_reduction),
    }
