"""Inputs for one deterministic workload and its dispatch orders."""

import json
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from pathlib import Path


@dataclass(frozen=True)
class Task:
    id: str
    release: int
    acceptance_review: str


@dataclass(frozen=True)
class Stage:
    id: str
    task: str
    duration: int
    after: tuple[str, ...] = ()


@dataclass(frozen=True)
class Review:
    id: str
    duration: int
    ready_after: dict[str, tuple[str, ...]]


@dataclass(frozen=True)
class Window:
    id: str
    start: int
    end: int
    missed: bool = False


@dataclass(frozen=True)
class Scenario:
    id: str
    time_unit: str
    horizon: int
    workers: int
    tasks: tuple[Task, ...]
    stages: tuple[Stage, ...]
    reviews: tuple[Review, ...]
    windows: tuple[Window, ...]
    dispatch_orders: dict[str, tuple[str, ...]]


def _integer(value: int, label: str, minimum: int = 0) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}")


def _identifier(value: str) -> None:
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError(f"invalid identifier {value!r}")


def _unique_ids(items: tuple, label: str) -> set[str]:
    ids = set()
    for item in items:
        _identifier(item.id)
        if item.id in ids:
            raise ValueError(f"duplicate {label} ID {item.id!r}")
        ids.add(item.id)
    return ids


def validate(scenario: Scenario) -> None:
    _identifier(scenario.id)
    if scenario.time_unit not in ("minute", "second"):
        raise ValueError("time_unit must be minute or second")
    _integer(scenario.horizon, "horizon", 1)
    _integer(scenario.workers, "workers", 1)
    tasks = _unique_ids(scenario.tasks, "task")
    stage_ids = _unique_ids(scenario.stages, "stage")
    review_ids = _unique_ids(scenario.reviews, "review")
    _unique_ids(scenario.windows, "window")
    if not tasks:
        raise ValueError("a scenario must have at least one task")
    if stage_ids & review_ids:
        raise ValueError("stage and review IDs must be distinct")

    prerequisites = {}
    task_items = {task_id: set() for task_id in tasks}
    reviews = {review.id: review for review in scenario.reviews}
    for stage in scenario.stages:
        _integer(stage.duration, f"{stage.id} duration", 1)
        if stage.task not in tasks:
            raise ValueError(f"{stage.id} refers to unknown task {stage.task!r}")
        task_items[stage.task].add(stage.id)
        prerequisites[stage.id] = set(stage.after)
    for review in scenario.reviews:
        _integer(review.duration, f"{review.id} duration", 1)
        if not review.ready_after or review.ready_after.keys() - tasks:
            raise ValueError(f"{review.id} must specify readiness for known tasks")
        prerequisites[review.id] = {
            item for required in review.ready_after.values() for item in required
        }
        for task_id in review.ready_after:
            task_items[task_id].add(review.id)

    for item_id, required in prerequisites.items():
        unknown = required - prerequisites.keys()
        if unknown:
            raise ValueError(f"{item_id} has unknown prerequisites {sorted(unknown)}")
    ancestors = {}
    try:
        for item_id in TopologicalSorter(prerequisites).static_order():
            ancestors[item_id] = prerequisites[item_id].union(
                *(ancestors[dependency] for dependency in prerequisites[item_id])
            )
    except CycleError as error:
        raise ValueError("stage and review dependencies must be acyclic") from error

    for task in scenario.tasks:
        _integer(task.release, f"{task.id} release")
        final = task.acceptance_review
        if final not in review_ids or final not in task_items[task.id]:
            raise ValueError(f"{task.id} needs an acceptance review that includes it")
        required = reviews[final].ready_after[task.id]
        ready_ancestors = set(required).union(*(ancestors[item_id] for item_id in required))
        if task_items[task.id] - {final} - ready_ancestors:
            raise ValueError(f"{final} must depend on all earlier work for {task.id}")

    prior_end = 0
    for window in scenario.windows:
        _integer(window.start, f"{window.id} start")
        _integer(window.end, f"{window.id} end", 1)
        if not prior_end <= window.start < window.end <= scenario.horizon:
            raise ValueError("windows must be ordered, nonoverlapping, and within the horizon")
        if type(window.missed) is not bool:
            raise ValueError(f"{window.id} missed must be a boolean")
        prior_end = window.end
    if not scenario.dispatch_orders:
        raise ValueError("dispatch_orders must contain at least one order")
    for name, order in scenario.dispatch_orders.items():
        _identifier(name)
        if len(order) != len(stage_ids) or set(order) != stage_ids:
            raise ValueError(f"dispatch order {name!r} must list each stage exactly once")


def _ids(value: list) -> tuple[str, ...]:
    if not isinstance(value, list):
        raise ValueError("prerequisites and dispatch orders must be arrays of IDs")
    for item in value:
        _identifier(item)
    return tuple(value)


def load_scenario(path: Path) -> Scenario:
    """Read and validate a version 1 JSON scenario."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    try:
        if type(data["schema_version"]) is not int or data["schema_version"] != 1:
            raise ValueError("schema_version must be 1")
        stages = tuple(
            Stage(**(item | {"after": _ids(item.get("after", []))}))
            for item in data["stages"]
        )
        reviews = tuple(
            Review(**(item | {"ready_after": {
                task: _ids(required) for task, required in item["ready_after"].items()
            }}))
            for item in data["reviews"]
        )
        default_order = {"default": [stage.id for stage in stages]}
        scenario = Scenario(
            id=data["id"],
            time_unit=data["time_unit"],
            horizon=data["horizon"],
            workers=data["workers"],
            tasks=tuple(Task(**item) for item in data["tasks"]),
            stages=stages,
            reviews=reviews,
            windows=tuple(Window(**item) for item in data["windows"]),
            dispatch_orders={
                name: _ids(order)
                for name, order in data.get("dispatch_orders", default_order).items()
            },
        )
        validate(scenario)
    except (AttributeError, KeyError, TypeError) as error:
        raise ValueError(f"invalid scenario structure: {error}") from error
    return scenario
