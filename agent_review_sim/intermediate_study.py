"""Compare dispatch policies with a mandatory intermediate implementation review."""

import json
from dataclasses import dataclass, replace
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from .duration_study import CONTRASTS, DurationStudy, read_study, run_cli
from .scenario import Review, Scenario, validate


def partition(total: int, position: Fraction) -> tuple[int, int]:
    first = min(total - 1, max(1, round(total * position)))
    return first, total - first


@dataclass(frozen=True)
class IntermediateStudy(DurationStudy):
    reference: Scenario
    positions: dict[str, Fraction]

    @property
    def contrasts(self) -> tuple[tuple[str, str], ...]:
        return (("point_forecast", "batching"), *CONTRASTS)

    def duration_vector(self, scenario: Scenario, transfer: float, seed: int) -> dict[str, int]:
        durations = super().duration_vector(self.reference, transfer, seed)
        stage = self.manifest["implementation_stage"]
        total = max(2, durations[stage])
        durations[stage] = total
        if scenario.id in self.positions:
            first, last = partition(total, self.positions[scenario.id])
            durations[stage] = first
            durations[self.manifest["continuation_stage"]] = last
        return durations


def split_implementation(reference: Scenario, data: dict, position: Fraction, name: str) -> Scenario:
    stage, = (stage for stage in reference.stages if stage.id == data["implementation_stage"])
    task, = (task for task in reference.tasks if task.id == stage.task)
    final, = (review for review in reference.reviews if review.id == task.acceptance_review)
    if final.ready_after != {task.id: (stage.id,)}:
        raise ValueError("the implementation stage must lead directly to its own final review")
    if not 0 < data["checkpoint_seconds"] < final.duration:
        raise ValueError("checkpoint must leave positive time for final acceptance")

    first, last = partition(stage.duration, position)
    checkpoint = Review(data["checkpoint_review"], data["checkpoint_seconds"], {task.id: (stage.id,)})
    continuation = replace(stage, id=data["continuation_stage"], duration=last, after=(checkpoint.id,))
    acceptance = replace(final, duration=final.duration - checkpoint.duration,
                         ready_after={task.id: (continuation.id,)})
    result = replace(
        reference,
        id=name,
        stages=tuple(replace(item, duration=first) if item.id == stage.id else item
                     for item in reference.stages) + (continuation,),
        reviews=tuple(acceptance if item.id == final.id else item for item in reference.reviews) + (checkpoint,),
        dispatch_orders={order: (*stages, continuation.id) for order, stages in reference.dispatch_orders.items()},
    )
    validate(result)
    return result


def read_config(manifest: Path) -> IntermediateStudy:
    content = manifest.read_text(encoding="utf-8-sig")
    data = json.loads(content)
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("intermediate study schema_version must be 1")
    for phase in ("forecast", "evaluation"):
        seed, draws = data[f"first_{phase}_seed"], data[f"{phase}_draws"]
        if type(seed) is not int or type(draws) is not int or draws < 1:
            raise ValueError(f"{phase} requires an integer starting seed and positive draw count")

    base = read_study(manifest.parent / data["duration_study"])
    reference, transfer = base.settings[data["reference_condition"]]
    positions = {name: Fraction(*ratio) for name, ratio in data["checkpoint_positions"].items()}
    if positions.keys() != {"early", "late"} or not 0 < positions["early"] < positions["late"] < 1:
        raise ValueError("checkpoint positions must give ordered early and late fractions between zero and one")
    settings = {"reference": (reference, transfer)}
    for name, position in positions.items():
        settings[name] = (split_implementation(reference, data, position, name), transfer)
    study = IntermediateStudy(
        data, base.main, base.timing, settings,
        {**base.input_hashes, "duration_study": base.input_hashes["manifest"],
         "manifest": sha256(content.encode("utf-8")).hexdigest()},
        reference, positions,
    )
    main_start = base.main["first_evaluation_seed"]
    seed_ranges = sorted((
        study.seeds("forecast"), study.seeds("evaluation"),
        base.seeds("forecast"), base.seeds("evaluation"),
        range(main_start, main_start + base.main["replicates"]),
    ), key=lambda seeds: seeds.start)
    if any(left.stop > right.start for left, right in zip(seed_ranges, seed_ranges[1:])):
        raise ValueError("intermediate, duration-aware and main-study seed ranges must be disjoint")
    return study


if __name__ == "__main__":
    run_cli(read_config, __doc__)
