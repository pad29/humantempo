import unittest
from dataclasses import replace
from pathlib import Path

from agent_review_sim.pilot import run_policy
from agent_review_sim.quota import QuotaConfig
from agent_review_sim.quota_study import quota_outcomes
from agent_review_sim.scenario import load_scenario
from agent_review_sim.simulation import DispatchPlan
from agent_review_sim.uncertainty import seconds

ROOT = Path(__file__).resolve().parents[1]


class QuotaTests(unittest.TestCase):
    def setUp(self):
        self.scenario = seconds(load_scenario(ROOT / "scenarios/pilot-dependent.json"))
        self.plan = DispatchPlan(("document", "specify", "explore", "implement"))
        self.quota = QuotaConfig(
            5, (2400,),
            {"document": 2, "specify": 2, "explore": 1, "implement": 2},
            {"accept-specification": 1, "accept-exploration": 0,
             "accept-documentation": 0, "accept-implementation": 0},
        )

    def run_policy(self, quota):
        return run_policy(self.scenario, "default", "batching", self.plan, quota=quota)

    def test_reservation_protects_the_gate_and_defers_worker_work(self):
        off = self.run_policy(self.quota)
        on = self.run_policy(replace(self.quota, reserve_for_reviews=True))
        off_metrics = quota_outcomes(self.scenario, off, 2400)
        on_metrics = quota_outcomes(self.scenario, on, 2400)
        self.assertEqual(off_metrics["quota_missed_windows"], 2)
        self.assertEqual(on_metrics["quota_missed_windows"], 0)
        self.assertEqual(off_metrics["stages_started_before_reset"], 3)
        self.assertEqual(on_metrics["stages_started_before_reset"], 2)
        self.assertEqual(on_metrics["stage_reserve_wait_minutes"], 1)
        self.assertEqual(on_metrics["stage_insufficient_balance_wait_minutes"], 58)
        self.assertEqual(on["metrics"]["accepted_at"]["specification"], 720)
        self.assertEqual(on_metrics["stage_start_capped_minutes_implement"], 40)
        self.assertEqual(on["metrics"]["all_accepted_at"], 3840)
        self.assertNotIn("implementation", off["metrics"]["accepted_at"])
        self.assertEqual(off["metrics"]["accepted_at"]["documentation"], 2040)
        charges = [event["review_id"] for event in off["events"]
                   if event["kind"] == "quota_charged" and "review_id" in event]
        self.assertEqual(charges, ["accept-specification"])

    def test_refill_can_recover_a_block_inside_the_same_window(self):
        run = self.run_policy(replace(self.quota, reset_times=(720,)))
        outcomes = quota_outcomes(self.scenario, run, 720)
        self.assertEqual(outcomes["quota_blocked_windows"], 1)
        self.assertEqual(outcomes["quota_missed_windows"], 0)
        self.assertEqual(run["metrics"]["accepted_at"]["specification"], 840)

    def test_ample_allowance_keeps_service_identical(self):
        unmetered = self.run_policy(None)
        for enabled in (False, True):
            run = self.run_policy(replace(self.quota, capacity=8, reserve_for_reviews=enabled))
            core = [event for event in run["events"] if "quota" not in event["kind"]]
            self.assertEqual(core, unmetered["events"])
            self.assertEqual(run["metrics"], unmetered["metrics"])
