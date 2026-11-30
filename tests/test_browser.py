from dataclasses import replace
import unittest

from agent_review_sim.browser_model import FIXTURE, comparison_payload, edited_scenario, scenario_inputs
from agent_review_sim.scenario import Review, Stage, Task, load_scenario, validate


class BrowserModelTests(unittest.TestCase):
    def setUp(self):
        self.scenario = load_scenario(FIXTURE)

    def test_default_orders_and_metrics(self):
        result = comparison_payload(self.scenario)
        self.assertEqual(result["batching"]["order"], ["hours", "seats", "sign"])
        self.assertEqual(result["planned"]["order"], ["seats", "hours", "sign"])
        self.assertEqual((result["batching"]["switches"], result["planned"]["switches"]), (6, 4))
        self.assertEqual((result["batching"]["all_accepted_at"], result["planned"]["all_accepted_at"]), (176, 156))

    def test_incomplete_run_has_no_all_accepted_time(self):
        scenario = edited_scenario(self.scenario, scenario_inputs(self.scenario) | {"windows": [[35, 85], [90, 93]]})
        for result in comparison_payload(scenario).values():
            self.assertEqual(result["accepted"], 2)
            self.assertIsNone(result["all_accepted_at"])

    def test_review_time_updates_both_policies_and_the_gate(self):
        scenario = edited_scenario(self.scenario, scenario_inputs(self.scenario) | {"review_duration": 7})
        for result in comparison_payload(scenario).values():
            self.assertEqual(result["review_time"], 21)
            self.assertEqual(result["accepted"], 3)
            self.assertTrue(all(span["end"] - span["start"] == 7 for span in result["timeline"]["review"]))
        run = comparison_payload(scenario)["batching"]["timeline"]
        accepted = next(span["end"] for span in run["review"] if span["id"] == "accept-seats")
        sign = next(span["start"] for span in run["work"] if span["id"] == "sign")
        self.assertEqual(sign, accepted)

    def test_invalid_and_out_of_range_inputs_explain_what_to_change(self):
        inputs = scenario_inputs(self.scenario)
        for overrides, error in (
            ({"windows": [[35, 85], [84, 100]]}, "Window 2 must start"),
            ({"windows": [[90, 85], [150, 230]]}, "Window 1 needs"),
            ({"review_duration": 0}, "Review time must be a whole number"),
            ({"review_duration": None}, "Review time must be a whole number"),
            ({"durations": {"hours": True, "seats": 25, "sign": 20}}, "whole number from 1"),
        ):
            with self.subTest(overrides=overrides), self.assertRaisesRegex(ValueError, error):
                edited_scenario(self.scenario, inputs | overrides)

    def test_projection_uses_scenario_task_ids_and_agent_assignments(self):
        base = self.scenario
        added = replace(base, workers=2, tasks=base.tasks + (Task("notice", 0, "accept-notice"),),
                        stages=base.stages + (Stage("draft-notice", "notice", 5),),
                        reviews=base.reviews + (Review("accept-notice", 3, {"notice": ("draft-notice",)}),),
                        dispatch_orders={"baseline": base.dispatch_orders["baseline"] + ("draft-notice",)})
        validate(added)
        result = comparison_payload(added)["batching"]
        self.assertEqual({bar["worker"] for bar in result["timeline"]["work"]}, {1, 2})
        self.assertIn("notice", {bar["task"] for bar in result["timeline"]["work"]})
        self.assertIn("accept-notice", {bar["id"] for bar in result["timeline"]["review"]})
        self.assertEqual(result["accepted"], 4)
