import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_review_sim.study import write_study
from agent_review_sim.study_metrics import activity_gap, paired_difference

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "experiments/chi-main-study.json"


class StudyTests(unittest.TestCase):
    def test_activity_gap_clips_review_to_the_allowed_clock_window(self):
        reviews = [(0, 5), (8, 10), (14, 19)]
        self.assertEqual(activity_gap(reviews, 4, 15), 4)
        self.assertEqual(activity_gap(reviews, 9, 9), 0)

    def test_paired_interval_uses_only_pairs_with_both_outcomes(self):
        pairs = [
            {"optimized": {"completion": 10}, "batching": {"completion": 20}},
            {"optimized": {"completion": None}, "batching": {"completion": 18}},
            {"optimized": {"completion": 15}, "batching": {"completion": 25}},
        ]
        difference = paired_difference(pairs, "optimized", "batching", "completion")
        self.assertEqual(difference["n"], 2)
        self.assertEqual(difference["mc95"], [-10, -10])
        self.assertEqual(difference["decreased"], 2)

    def test_small_study_matches_policy_inputs_and_keeps_stress_separate(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        data.update(replicates=2, first_evaluation_seed=11, hindsight_draws_per_cell=1)
        data["trace_summary"] = str((MANIFEST.parent / data["trace_summary"]).resolve())
        data["workloads"] = {
            key: str((MANIFEST.parent / path).resolve()) for key, path in data["workloads"].items()
        }
        rows = []
        with TemporaryDirectory() as temp:
            config = Path(temp) / "test-study.json"
            config.write_text(json.dumps(data), encoding="utf-8")
            summary = write_study(config, rows.append)
        self.assertEqual(summary["main_policy_runs"], 48)
        self.assertEqual(summary["stress_policy_runs"], 6)
        self.assertEqual(len(summary["settings"]), 8)
        self.assertEqual(len(summary["hindsight"]), 8)
        for bound in summary["hindsight"]:
            self.assertEqual(bound["candidates_evaluated"], 121)
            self.assertGreaterEqual(bound["reduction_bound_vs_batching"], 0)

        matched = {}
        for row in rows:
            runs = row["runs"]
            self.assertEqual(runs["immediate"]["metrics"], runs["batching"]["metrics"])
            self.assertEqual(runs["batching"]["off_window_deliveries"], 0)
            if row["phase"] == "main":
                key = (row["seed"], summary["settings"][row["setting"]]["duration_level"])
                durations = row["realized_stage_seconds"]
                self.assertEqual(durations, matched.setdefault(key, durations))
        self.assertEqual(len(matched), 4)
        overload = summary["stress"]["overload"]["policy_outcomes"]
        self.assertTrue(all(outcome["goals_accepted"] <= 3 for outcome in overload.values()))
        missed = summary["stress"]["missed-second-window"]["policy_outcomes"]
        self.assertTrue(all(outcome["unattended_windows"] == 1 for outcome in missed.values()))


if __name__ == "__main__":
    unittest.main()
