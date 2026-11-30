import json
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agent_review_sim.duration_study import evaluate, read_study, select_plans

MANIFEST = Path(__file__).resolve().parents[1] / "experiments/chi-duration-aware.json"


class DurationStudyTests(unittest.TestCase):
    def test_small_followup_scores_shared_forecasts_then_evaluates_saved_plans(self):
        full = read_study(MANIFEST)
        study = replace(full, manifest={
            **full.manifest, "forecast_draws": 2, "evaluation_draws": 3,
        })
        selections = select_plans(study)
        self.assertEqual(len(selections["settings"]), 8)
        for setting in selections["settings"].values():
            self.assertEqual(setting["candidates_evaluated"], 121)
            self.assertEqual(setting["batching"]["candidate_index"], 0)
            scores = [setting[key]["forecast_score"] for key in (
                "batching", "point_forecast", "duration_aware",
            )]
            ranks = [
                (score["goals_accepted"], -score["switches"], score["longest_full_gap_minutes"])
                for score in scores
            ]
            self.assertEqual(ranks[-1], max(ranks))
            if ranks[0] == ranks[-1]:
                self.assertEqual(setting["duration_aware"]["candidate_index"], 0)

        rows = []
        with patch("agent_review_sim.duration_study.choose_plan", side_effect=AssertionError):
            result = evaluate(study, json.loads(json.dumps(selections)), rows.append)
        self.assertEqual(result["policy_runs"], 72)
        self.assertEqual(len(rows), 24)
        self.assertEqual({row["seed"] for row in rows}, set(study.seeds("evaluation")))
        self.assertTrue(set(study.seeds("evaluation")).isdisjoint(study.seeds("forecast")))
        for row in rows:
            for run in row["runs"].values():
                starts = {e["stage_id"]: e["time"] for e in run["events"]
                          if e["kind"] == "stage_started"}
                for event in run["events"]:
                    if event["kind"] == "stage_completed":
                        stage = event["stage_id"]
                        self.assertEqual(event["time"] - starts[stage],
                                         row["realized_stage_seconds"][stage])
        with self.assertRaisesRegex(ValueError, "must match"):
            evaluate(study, {**selections, "input_sha256": {}}, rows.append)

    def test_manifest_rejects_seed_overlap_with_main_study(self):
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        data["main_study"] = str(MANIFEST.parent / data["main_study"])
        data["first_evaluation_seed"] = 2026111000
        with TemporaryDirectory() as temp:
            path = Path(temp) / "overlap.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "seeds must be disjoint"):
                read_study(path)
