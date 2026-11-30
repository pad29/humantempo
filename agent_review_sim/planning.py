"""Choose a dispatch plan by simulating candidates on point forecasts."""

from dataclasses import dataclass
from itertools import permutations

from .metrics import summarize
from .scenario import Scenario
from .simulation import DispatchPlan, Simulation

Score = tuple[int, int, int]


@dataclass(frozen=True)
class PlanSearch:
    plan: DispatchPlan | None
    score: Score
    candidates_evaluated: int


def score_plan(forecast: Scenario, order: str, plan: DispatchPlan | None) -> Score:
    events = Simulation(forecast, order, "batching", plan=plan).run()
    metrics = summarize(forecast, events)
    return len(metrics["accepted_at"]), -metrics["switch_count"], metrics["longest_gap"]


def candidate_plans(scenario: Scenario, order: str, defer_until: tuple[int, ...]):
    """Enumerate ready-first and fixed-priority plans in tie-breaking order."""
    if any(type(time) is not int or not 0 < time < scenario.horizon for time in defer_until):
        raise ValueError("deferral times must be positive integers before the horizon")
    stage_ids = scenario.dispatch_orders[order]
    yield None
    bounds = [{}] + [
        {stage_id: time} for time in sorted(set(defer_until)) for stage_id in stage_ids
    ]
    for not_before in bounds:
        for priority in permutations(stage_ids):
            yield DispatchPlan(priority, not_before)


def choose_plan(forecast: Scenario, order: str, defer_until: tuple[int, ...]) -> PlanSearch:
    """Search ready-first and fixed-priority plans with at most one deferred stage."""
    plans = candidate_plans(forecast, order, defer_until)
    best_plan = next(plans)
    best_score = score_plan(forecast, order, best_plan)
    evaluated = 1
    for evaluated, plan in enumerate(plans, 2):
        score = score_plan(forecast, order, plan)
        if score > best_score:
            best_plan = plan
            best_score = score
    return PlanSearch(best_plan, best_score, evaluated)
