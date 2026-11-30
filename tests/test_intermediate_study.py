import unittest
from pathlib import Path

from agent_review_sim.intermediate_study import read_config
from agent_review_sim.planning import candidate_plans
from agent_review_sim.simulation import Simulation
from agent_review_sim.uncertainty import realize

MANIFEST = Path(__file__).resolve().parents[1] / "experiments/chi-intermediate-review.json"


class IntermediateStudyTests(unittest.TestCase):
    def test_graphs_preserve_work_and_review_effort_and_gate_the_continuation(self):
        study = read_config(MANIFEST)
        seed = study.seeds("forecast").start
        reference, transfer = study.settings["reference"]
        original = study.duration_vector(reference, transfer, seed)
        for name, (scenario, transfer) in study.settings.items():
            durations = study.duration_vector(scenario, transfer, seed)
            self.assertEqual(sum(durations.values()), sum(original.values()))
            self.assertEqual(sum(review.duration for review in scenario.reviews), 480)
            self.assertEqual(len(list(candidate_plans(scenario, study.order, study.bounds))),
                             121 if name == "reference" else 721)
            if name == "reference":
                continue
            self.assertEqual(durations["implement"] + durations["implement-continue"], original["implement"])
            # A short implementation can clear both reviews with the regular calendar.
            actual = realize(scenario, {**durations, "implement": 60, "implement-continue": 60})
            events = Simulation(actual, study.order, "batching").run()
            gate = next(event for event in events if event["kind"] == "review_approved"
                        and event["review_id"] == "review-implementation-checkpoint")
            resumed = next(event for event in events if event["kind"] == "stage_started"
                           and event["stage_id"] == "implement-continue")
            accepted = next(event for event in events if event["kind"] == "task_accepted"
                            and event["task_id"] == "implementation")
            self.assertLessEqual(gate["time"], resumed["time"])
            self.assertEqual(accepted["review_id"], "accept-implementation")
            self.assertGreater(accepted["time"], resumed["time"])
