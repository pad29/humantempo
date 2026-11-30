"""Run deterministic stages and reviews on a SimPy clock."""

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from typing import Literal

import simpy

from .quota import Allowance, QuotaConfig
from .scenario import Review, Scenario, Stage, Window
from .scheduling import dispatch_order, review_fits, window_at

Delivery = Literal["immediate", "batching"]
Event = dict[str, str | int | bool]


@dataclass(frozen=True)
class DispatchPlan:
    """Priority among eligible stages and optional earliest start times."""

    priority: tuple[str, ...]
    not_before: dict[str, int] = field(default_factory=dict)


class Simulation:
    """Compare dispatch orders using the same workload and review rules."""

    def __init__(
        self, scenario: Scenario, order: str, delivery: Delivery, *,
        plan: DispatchPlan | None = None, quota: QuotaConfig | None = None,
    ):
        if delivery not in ("immediate", "batching"):
            raise ValueError(f"unknown delivery policy {delivery!r}")
        priority = scenario.dispatch_orders[order]
        self.not_before = {}
        if plan is not None:
            if len(plan.priority) != len(priority) or set(plan.priority) != set(priority):
                raise ValueError("plan priority must list each stage exactly once")
            if plan.not_before.keys() - set(priority) or any(
                type(time) is not int or not 0 <= time < scenario.horizon
                for time in plan.not_before.values()
            ):
                raise ValueError("plan start bounds must name stages and fall within the horizon")
            priority = plan.priority
            self.not_before = dict(plan.not_before)
        self.use_plan = plan is not None
        self.scenario = scenario
        self.delivery = delivery
        self.env = simpy.Environment()
        self.events: list[Event] = []
        self.allowance = None if quota is None else Allowance(quota, scenario, self.record)
        self.authorized: set[str] = set()
        self.accepted: set[str] = set()
        self.completed: set[str] = set()
        self.waiting_stages = {stage.id: stage for stage in scenario.stages}
        self.ready_stages: dict[str, int] = {}
        self.stage_rank = {stage_id: rank for rank, stage_id in enumerate(priority)}
        self.free_workers = set(range(1, scenario.workers + 1))
        self.reviewer_busy_until = 0
        self.ready_members = {review.id: set() for review in scenario.reviews}
        self.held_tasks: dict[str, list[str]] = {review.id: [] for review in scenario.reviews}
        self.ready_reviews: dict[str, int] = {}
        self.delivered: set[str] = set()
        self.acceptance_reviews = {task.id: task.acceptance_review for task in scenario.tasks}
        self.reviews = {review.id: review for review in scenario.reviews}

    def record(self, kind: str, **fields: str | int | bool) -> None:
        self.events.append({"kind": kind, "time": self.env.now, **fields})

    def complete_after(self, duration: int, finish: Callable[[], None]) -> None:
        event = self.env.timeout(duration)
        event.callbacks.append(lambda _: finish())

    def finish_stage(self, stage: Stage, worker: int) -> None:
        self.free_workers.add(worker)
        self.completed.add(stage.id)
        self.record("stage_completed", task_id=stage.task, stage_id=stage.id, worker=worker)

    def finish_review(self, review: Review, window: Window) -> None:
        self.completed.add(review.id)
        self.record("review_completed", review_id=review.id, window_id=window.id)
        self.record("review_approved", review_id=review.id)
        for task_id in self.held_tasks[review.id]:
            if self.acceptance_reviews[task_id] == review.id:
                self.accepted.add(task_id)
                self.record("task_accepted", task_id=task_id, review_id=review.id)
            else:
                self.record("task_resumed", task_id=task_id, review_id=review.id)

    def hold_task(self, task_id: str, review_id: str) -> None:
        held = self.held_tasks[review_id]
        if task_id not in held:
            held.append(task_id)
            self.record("task_held", task_id=task_id, review_id=review_id)

    def update_readiness(self) -> None:
        now = self.env.now
        for task in self.scenario.tasks:
            if task.id not in self.authorized and task.release <= now:
                self.authorized.add(task.id)
                self.record("task_authorized", task_id=task.id)

        for stage in self.waiting_stages.values():
            if (
                stage.id not in self.ready_stages
                and stage.task in self.authorized
                and self.completed.issuperset(stage.after)
            ):
                self.ready_stages[stage.id] = now
                self.record("stage_ready", task_id=stage.task, stage_id=stage.id)

        for review in self.scenario.reviews:
            if review.id in self.ready_reviews:
                continue
            members = self.ready_members[review.id]
            for task_id, required in review.ready_after.items():
                if (
                    task_id not in members
                    and task_id in self.authorized
                    and self.completed.issuperset(required)
                ):
                    members.add(task_id)
                    self.hold_task(task_id, review.id)
            if len(members) == len(review.ready_after):
                self.ready_reviews[review.id] = now
                self.record("review_ready", review_id=review.id)

        # A ready approval can also block a stage belonging to another task.
        for stage in self.waiting_stages.values():
            if stage.task not in self.authorized:
                continue
            unmet = [item for item in stage.after if item not in self.completed]
            if all(item in self.ready_reviews for item in unmet):
                for review_id in unmet:
                    self.hold_task(stage.task, review_id)

    def dispatch_stages(self) -> None:
        ordered = dispatch_order(
            self.ready_stages, self.stage_rank, self.not_before, self.use_plan, self.env.now,
        )
        workers = iter(sorted(self.free_workers))
        worker = next(workers, None)
        blocked = []
        for stage_id in ordered:
            if worker is None:
                break
            if self.allowance is not None:
                if self.allowance.stage_block_reason(stage_id) is not None:
                    blocked.append(stage_id)
                    continue
                self.allowance.charge_stage(stage_id)
            stage = self.waiting_stages.pop(stage_id)
            del self.ready_stages[stage_id]
            self.free_workers.remove(worker)
            self.record("stage_started", task_id=stage.task, stage_id=stage.id, worker=worker)
            self.complete_after(stage.duration, partial(self.finish_stage, stage, worker))
            worker = next(workers, None)
        if self.allowance is not None:
            holds = {}
            if self.free_workers:
                for stage_id in blocked:
                    reason = self.allowance.stage_block_reason(stage_id)
                    if reason is not None:
                        holds[stage_id] = reason
            self.allowance.update_stage_holds(holds)

    def dispatch_reviews(self, window: Window | None) -> None:
        now = self.env.now
        service_start = max(now, self.reviewer_busy_until)
        opening = window is not None and now == window.start
        for review_id in self.ready_reviews:
            if review_id in self.delivered:
                continue
            if self.delivery == "immediate" or opening or review_fits(
                window, service_start, self.reviews[review_id].duration
            ):
                self.delivered.add(review_id)
                self.record("review_delivered", review_id=review_id, in_window=window is not None)

        if now < self.reviewer_busy_until or window is None or window.missed:
            return
        for review_id in self.ready_reviews:
            review = self.reviews[review_id]
            if (
                review_id in self.completed
                or review_id not in self.delivered
                or not review_fits(window, service_start, review.duration)
            ):
                continue
            if self.allowance is not None and not self.allowance.admit_review(review_id, window.id):
                continue
            self.reviewer_busy_until = now + review.duration
            self.record("review_started", review_id=review_id, window_id=window.id)
            self.complete_after(review.duration, partial(self.finish_review, review, window))
            break

    def log_unfinished(self) -> None:
        for review in self.scenario.reviews:
            if review.id in self.completed:
                continue
            ready = self.ready_reviews.get(review.id)
            if ready is None:
                reason = "prerequisites_unmet"
            elif any(
                not window.missed and max(ready, window.start) + review.duration <= window.end
                for window in self.scenario.windows
            ):
                reason = "not_served"
            else:
                reason = "no_window_fit"
            self.record("review_unfinished", review_id=review.id, reason=reason)
        for task in self.scenario.tasks:
            if task.id not in self.accepted:
                self.record("task_unfinished", task_id=task.id, authorized=task.id in self.authorized)

    def run(self) -> list[Event]:
        """Settle simultaneous completions before checking eligibility and dispatch."""
        horizon = self.scenario.horizon
        windows = self.scenario.windows
        decision_times = {0, horizon, *self.not_before.values()}
        if self.allowance is not None:
            decision_times.update(self.allowance.reset_times)
        decision_times.update(task.release for task in self.scenario.tasks if task.release <= horizon)
        for window in windows:
            decision_times.update((window.start, window.end))
        for time in sorted(decision_times):
            self.env.timeout(time)

        # Drain the entire timestamp, including completion events exactly at the horizon.
        while (now := self.env.peek()) <= horizon:
            while self.env.peek() == now:
                self.env.step()
            if self.allowance is not None and now in self.allowance.reset_times:
                self.allowance.reset()
            for window in windows:
                if window.end == now:
                    self.record("window_closed", window_id=window.id)
                if window.start == now:
                    self.record("window_opened", window_id=window.id, missed=window.missed)
            self.update_readiness()
            if now == horizon:
                break
            current = window_at(windows, now)
            self.dispatch_reviews(current)
            self.dispatch_stages()

        if self.allowance is not None:
            self.allowance.update_stage_holds({})
        self.log_unfinished()
        self.record("run_ended")
        return self.events
