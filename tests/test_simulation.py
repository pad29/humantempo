import unittest
from dataclasses import replace
from pathlib import Path

from agent_review_sim.metrics import summarize
from agent_review_sim.scenario import Review, Scenario, Task, Window, load_scenario, validate
from agent_review_sim.simulation import Simulation

FIGURE_3 = Path(__file__).resolve().parents[1] / "scenarios" / "iui-figure-3.json"


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.scenario = load_scenario(FIGURE_3)

    def run_scenario(self, order="A-first", delivery="batching", scenario=None):
        scenario = self.scenario if scenario is None else scenario
        validate(scenario)
        events = Simulation(scenario, order, delivery).run()
        return events, summarize(scenario, events)

    def test_figure_3_matches_study(self):
        expected = {
            "A-first": ([(30, 32), (60, 62)], 30, 30, 64, 62, [
                ("A-work", 0), ("B-first-stage", 20), ("B-second-stage", 32),
            ]),
            "B-first": ([(10, 12), (40, 42)], 48, 28, 16, 42, [
                ("B-first-stage", 0), ("A-work", 10), ("B-second-stage", 30),
            ]),
        }
        for order, (reviews, gap, pending_gap, wait, accepted, stages) in expected.items():
            with self.subTest(order=order):
                events, metrics = self.run_scenario(order)
                self.assertEqual(metrics["review_intervals"], reviews)
                self.assertEqual(metrics["switch_count"], 4)
                self.assertEqual(metrics["review_time"], 4)
                self.assertEqual(metrics["longest_gap"], gap)
                self.assertEqual(metrics["longest_gap_pending"], pending_gap)
                self.assertEqual(metrics["human_input_wait"], wait)
                self.assertEqual(metrics["worker_time"], 40)
                self.assertEqual(metrics["accepted_at"], {"A": accepted, "B": accepted})
                self.assertEqual(
                    [(event["stage_id"], event["time"]) for event in events
                     if event["kind"] == "stage_started"],
                    stages,
                )

    def test_batching_admits_mid_window_arrival(self):
        stages = list(self.scenario.stages)
        stages[1] = replace(stages[1], duration=11)
        windows = (Window("first", 10, 13), *self.scenario.windows[1:])
        scenario = replace(self.scenario, stages=tuple(stages), windows=windows)
        events, batched = self.run_scenario("B-first", scenario=scenario)
        _, immediate = self.run_scenario("B-first", "immediate", scenario)
        self.assertEqual(batched["review_intervals"][0], (11, 13))
        self.assertEqual(batched, immediate)
        self.assertIn(
            {"kind": "review_delivered", "review_id": "approve-B", "time": 11, "in_window": True},
            events,
        )

    def test_missed_window_preserves_gate_and_delivery_can_differ(self):
        windows = tuple(
            replace(window, missed=True) if window.id == "window-30" else window
            for window in self.scenario.windows
        )
        scenario = replace(self.scenario, windows=windows)
        batched_events, batched = self.run_scenario(scenario=scenario)
        immediate_events, immediate = self.run_scenario(delivery="immediate", scenario=scenario)
        self.assertEqual(batched["review_intervals"], [(40, 42), (60, 62)])
        self.assertEqual(batched["missed_windows"], ["window-30"])
        self.assertEqual(batched, immediate)
        for events, time in [(batched_events, 60), (immediate_events, 52)]:
            self.assertIn(
                {"kind": "review_delivered", "review_id": "accept-both",
                 "time": time, "in_window": time == 60},
                events,
            )
            self.assertIn(
                {"kind": "stage_started", "stage_id": "B-second-stage",
                 "task_id": "B", "worker": 1, "time": 42},
                events,
            )

    def test_batching_checks_time_after_in_progress_review(self):
        final = self.scenario.reviews[1]
        reviews = (
            Review("accept-A", 4, {"A": ()}),
            replace(final, ready_after={"B": ("B-first-stage",)}),
        )
        scenario = replace(
            self.scenario,
            tasks=(Task("A", 0, "accept-A"), self.scenario.tasks[1]),
            stages=(replace(self.scenario.stages[1], duration=11),),
            reviews=reviews,
            windows=(Window("first", 10, 15), Window("second", 20, 22)),
            dispatch_orders={"default": ("B-first-stage",)},
        )
        events, batched = self.run_scenario("default", scenario=scenario)
        _, immediate = self.run_scenario("default", "immediate", scenario)
        self.assertEqual(batched["review_intervals"], [(10, 14), (20, 22)])
        self.assertEqual(batched, immediate)
        self.assertIn(
            {"kind": "review_delivered", "review_id": "accept-both", "time": 20, "in_window": True},
            events,
        )

    def test_review_that_cannot_fit_keeps_work_unaccepted(self):
        reviews = (self.scenario.reviews[0], replace(self.scenario.reviews[1], duration=3))
        events, metrics = self.run_scenario(scenario=replace(self.scenario, reviews=reviews))
        self.assertEqual(metrics["accepted_at"], {})
        self.assertIsNone(metrics["all_accepted_at"])
        self.assertEqual(metrics["unfinished_tasks"], ["A", "B"])
        self.assertEqual(metrics["longest_gap_pending"], 58)
        self.assertEqual(metrics["human_input_wait_by_task"], {"A": 70, "B": 50})
        self.assertIn(
            {"kind": "review_unfinished", "review_id": "accept-both",
             "reason": "no_window_fit", "time": 90},
            events,
        )

    def test_adjacent_reviews_and_acceptance_at_horizon(self):
        scenario = Scenario(
            id="boundary", time_unit="minute", horizon=4, workers=1,
            tasks=(Task("A", 0, "accept-A"), Task("B", 0, "accept-B")),
            stages=(),
            reviews=(Review("accept-A", 2, {"A": ()}), Review("accept-B", 2, {"B": ()})),
            windows=(Window("first", 0, 2), Window("second", 2, 4)),
            dispatch_orders={"default": ()},
        )
        _, metrics = self.run_scenario("default", scenario=scenario)
        self.assertEqual(metrics["review_intervals"], [(0, 2), (2, 4)])
        self.assertEqual(metrics["switch_count"], 0)
        self.assertEqual(metrics["review_time"], 4)
        self.assertEqual(metrics["longest_gap"], 0)
        self.assertEqual(metrics["all_accepted_at"], 4)

    def test_two_workers_can_start_independent_stages_together(self):
        scenario = replace(self.scenario, workers=2)
        events, metrics = self.run_scenario(scenario=scenario)
        starts = [(event["time"], event["worker"]) for event in events
                  if event["kind"] == "stage_started"]
        self.assertEqual(starts, [(0, 1), (0, 2), (12, 2)])
        self.assertEqual(metrics["worker_time"], 40)
        self.assertEqual(metrics["all_accepted_at"], 32)

    def test_work_in_progress_is_clipped_at_horizon(self):
        scenario = replace(self.scenario, horizon=15, windows=())
        _, metrics = self.run_scenario(scenario=scenario)
        self.assertEqual(metrics["worker_time"], 15)
        self.assertEqual(metrics["longest_gap_pending"], 15)
        self.assertEqual(metrics["unfinished_tasks"], ["A", "B"])

    def test_dependency_cycle_is_rejected(self):
        stages = list(self.scenario.stages)
        stages[1] = replace(stages[1], after=("approve-B",))
        with self.assertRaisesRegex(ValueError, "must be acyclic"):
            validate(replace(self.scenario, stages=tuple(stages)))

    def test_premature_acceptance_is_rejected(self):
        intermediate, final = self.scenario.reviews
        final = replace(final, ready_after={"A": (), "B": ("A-work", "B-second-stage")})
        with self.assertRaisesRegex(ValueError, "all earlier work for A"):
            validate(replace(self.scenario, reviews=(intermediate, final)))


if __name__ == "__main__":
    unittest.main()
