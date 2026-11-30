"""Shared allowance and quota events for one simulation run."""

from collections.abc import Callable
from dataclasses import dataclass

from .scenario import Scenario


@dataclass(frozen=True)
class QuotaConfig:
    capacity: int
    reset_times: tuple[int, ...]
    worker_costs: dict[str, int]
    review_costs: dict[str, int]
    reserve_for_reviews: bool = False

    def validate(self, scenario: Scenario) -> None:
        if type(self.capacity) is not int or self.capacity < 0:
            raise ValueError("quota capacity must be a nonnegative integer")
        if type(self.reserve_for_reviews) is not bool:
            raise ValueError("reserve_for_reviews must be a boolean")
        if (
            any(type(time) is not int or not 0 < time < scenario.horizon for time in self.reset_times)
            or tuple(sorted(set(self.reset_times))) != self.reset_times
        ):
            raise ValueError("quota resets must be unique increasing times inside the horizon")
        for costs, items in ((self.worker_costs, scenario.stages), (self.review_costs, scenario.reviews)):
            if costs.keys() != {item.id for item in items} or any(
                type(cost) is not int or cost < 0 for cost in costs.values()
            ):
                raise ValueError("quota costs must give one nonnegative integer per stage and review")


class Allowance:
    def __init__(self, config: QuotaConfig, scenario: Scenario, record: Callable[..., None]):
        config.validate(scenario)
        self.capacity = config.capacity
        self.reset_times = (0, *config.reset_times)
        self.worker_costs = dict(config.worker_costs)
        self.review_costs = dict(config.review_costs)
        self.reserve = sum(self.review_costs.values()) if config.reserve_for_reviews else 0
        self.balance = 0
        self.record = record
        self.review_blocks: set[tuple[str, str]] = set()
        self.stage_holds: dict[str, str] = {}

    def reset(self) -> None:
        self.balance = self.capacity
        self.record("quota_reset", balance=self.balance, reserved=self.reserve)

    def stage_block_reason(self, stage_id: str) -> str | None:
        cost = self.worker_costs[stage_id]
        if not cost:
            return None
        if cost > self.balance:
            return "insufficient_balance"
        if cost > self.balance - self.reserve:
            return "review_reserve"
        return None

    def charge_stage(self, stage_id: str) -> None:
        cost = self.worker_costs[stage_id]
        if cost:
            self.balance -= cost
            self.record("quota_charged", stage_id=stage_id, units=cost,
                        balance=self.balance, reserved=self.reserve)

    def admit_review(self, review_id: str, window_id: str) -> bool:
        cost = self.review_costs[review_id]
        if cost > self.balance:
            opportunity = (review_id, window_id)
            if opportunity not in self.review_blocks:
                self.review_blocks.add(opportunity)
                self.record("review_quota_blocked", review_id=review_id, window_id=window_id,
                            required=cost, balance=self.balance)
            return False
        if cost:
            self.balance -= cost
            self.reserve = max(0, self.reserve - cost)
            self.record("quota_charged", review_id=review_id, units=cost,
                        balance=self.balance, reserved=self.reserve)
        return True

    def update_stage_holds(self, holds: dict[str, str]) -> None:
        for stage_id, reason in self.stage_holds.items():
            if holds.get(stage_id) != reason:
                self.record("stage_quota_wait_ended", stage_id=stage_id, reason=reason)
        for stage_id, reason in holds.items():
            if self.stage_holds.get(stage_id) != reason:
                self.record("stage_quota_wait_started", stage_id=stage_id, reason=reason)
        self.stage_holds = holds
