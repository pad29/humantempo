"""Draw matched machine durations using trace-informed relative spread."""

from dataclasses import replace
from hashlib import sha256
from math import exp, isfinite, log
from random import Random
from statistics import NormalDist

from .scenario import Scenario

P90_STANDARD_NORMAL = NormalDist().inv_cdf(0.9)


def realize(scenario: Scenario, durations: dict[str, int]) -> Scenario:
    if durations.keys() != {stage.id for stage in scenario.stages} or any(
        type(duration) is not int or duration <= 0 for duration in durations.values()
    ):
        raise ValueError("realized durations must give one positive integer per stage")
    return replace(scenario, stages=tuple(
        replace(stage, duration=durations[stage.id]) for stage in scenario.stages
    ))


def seconds(scenario: Scenario) -> Scenario:
    if scenario.time_unit == "second":
        return scenario
    return replace(
        scenario,
        time_unit="second",
        horizon=scenario.horizon * 60,
        tasks=tuple(replace(task, release=task.release * 60) for task in scenario.tasks),
        stages=tuple(replace(stage, duration=stage.duration * 60) for stage in scenario.stages),
        reviews=tuple(replace(review, duration=review.duration * 60) for review in scenario.reviews),
        windows=tuple(
            replace(window, start=window.start * 60, end=window.end * 60)
            for window in scenario.windows
        ),
    )


def draw_durations(scenario: Scenario, settings: dict, timing: dict) -> dict:
    """Use each forecast as a median and transfer a fraction of trace log spread."""
    seed = settings["seed"]
    transfer = settings["spread_transfer"]
    archetypes = settings["stage_archetypes"]
    if type(seed) is not int:
        raise ValueError("duration seed must be an integer")
    if type(transfer) not in (float, int) or not isfinite(transfer) or not 0 <= transfer <= 1:
        raise ValueError("spread_transfer must be between zero and one")
    if not isinstance(archetypes, dict) or archetypes.keys() != {stage.id for stage in scenario.stages}:
        raise ValueError("stage_archetypes must name every stage exactly once")

    draws = {}
    for stage in scenario.stages:
        archetype = archetypes[stage.id]
        trace = timing["cohorts"][archetype]["model_or_tool_busy"]
        p50, p90 = trace["p50"], trace["p90"]
        if not (isfinite(p50) and isfinite(p90) and 0 < p50 <= p90):
            raise ValueError(f"{archetype} needs positive, ordered timing quantiles")
        ratio = (p90 / p50) ** transfer
        stage_seed = sha256(f"{seed}:{stage.id}".encode()).digest()
        deviation = Random(stage_seed).gauss(0, log(ratio) / P90_STANDARD_NORMAL)
        draws[stage.id] = {
            "archetype": archetype,
            "forecast_seconds": stage.duration,
            "p90_multiplier": round(ratio, 6),
            "realized_seconds": max(1, round(stage.duration * exp(deviation))),
        }
    return draws
