"""Contracts at the campaign, environment and evidence entry points."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from kangti.campaign.config import load_campaign_config
from kangti.io import digest, read_json, write_json
from kangti.records.evidence import collect_inner_calls, read_status, write_report
from kangti.records.report import inner_rewards
from kangti.scoring.protocol import verify_reward_lock

ROOT = Path(__file__).resolve().parents[1]


class CohesionTests(unittest.TestCase):
    def test_profile_preserves_existing_scientific_and_collection_contract(self):
        cfg, sources = load_campaign_config(ROOT, "configs/campaigns/pdl1.json")
        old = read_json(ROOT / "research/configs/rewards/releases/pdl1-v2-modular.lock.json")
        self.assertEqual(digest(cfg["calculator"]), old["calculator_sha256"])
        self.assertEqual(digest(read_json(ROOT / cfg["reward_config"])), old["reward_sha256"])
        self.assertEqual((cfg["rounds"], cfg["tasks_per_round"], cfg["candidate_count"]), (2, 2, 1))
        self.assertEqual((cfg["planner_model"], cfg["worker_model"]), ("gpt-6-astra", "gpt-6-astra"))
        self.assertEqual((cfg["budget_seconds"], cfg["exploration"]["max_gpu_calls_per_task"]), (28800, 8))
        self.assertEqual(cfg["gpu_ids"], [0, 1])
        self.assertTrue(cfg["agent_uses_gpu"])
        self.assertTrue(cfg["capture_native_sessions"])
        self.assertIn("configs/environments/biology.json", {s["path"] for s in sources})
        self.assertIn("reward", cfg["toolbox"]["description"]["available"])

    def test_tool_extension_does_not_change_scientific_environment_lock(self):
        cfg, _ = load_campaign_config(ROOT, "configs/campaigns/pdl1.json")
        reward = read_json(ROOT / cfg["reward_config"])
        # The semantic lock is checked separately from installed asset hashes.
        cfg["reward_lock"]["files"] = {}
        expanded = copy.deepcopy(cfg)
        expanded["gpu_ids"] = [2]
        expanded["toolbox"]["new_design_tool"] = {"model": "fixture"}
        verify_reward_lock(ROOT, expanded, reward)
        expanded["toolbox"]["numbering_versions"]["anarcii"] = "different"
        with self.assertRaisesRegex(ValueError, "Measurement environment"):
            verify_reward_lock(ROOT, expanded, reward)
        expanded = copy.deepcopy(cfg)
        expanded["calculator"]["ipsae"]["pae_cutoff"] = 15
        with self.assertRaisesRegex(ValueError, "calculator configuration"):
            verify_reward_lock(ROOT, expanded, reward)

    def test_live_status_audit_and_final_summary_share_tool_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp).resolve()
            task = run / "round-000/tasks/fixture"
            attempt = task / "attempt-01"
            work = attempt / "work"
            write_json(run / "state.json", {"status": "running"})
            finished = {"tool": "reward", "status": "completed", "output": str(work / "done")}
            pending = {"tool": "predict", "status": "running", "output": str(work / "pending")}
            write_json(work / "done/call.json", finished)
            write_json(work / "pending/call.json", pending)
            write_json(work / "done/reward-report.json", {"complete_batch": True, "pass_rate": 0, "candidates": []})
            (work / "tool-events.jsonl").write_text(json.dumps(finished) + "\n")
            status = {"status": "running", "attempt": 1, "task_id": "fixture",
                      "target_id": "fixture", "workspace": str(work), "inner_calls": []}
            write_json(task / "status.json", status)
            live = read_status(run)
            self.assertEqual([c["status"] for c in live["results"][0]["inner_calls"]], ["completed", "running"])
            self.assertEqual(len(inner_rewards(status, attempt)), 1)
            # After exit the unclosed call becomes interrupted, not a fabricated result.
            status.update(status="runtime_failed", inner_calls=collect_inner_calls(work))
            write_json(task / "status.json", status)
            final = read_status(run)
            self.assertEqual([c["status"] for c in final["results"][0]["inner_calls"]], ["completed", "interrupted"])
            write_report(run, {"name": "fixture"}, {"version": "fixture"})
            self.assertEqual(read_json(run / "results.json"), final["results"])
            self.assertEqual(len(inner_rewards(status, attempt)), 1)
            self.assertEqual(final["counts"]["independently_evaluated"], 0)
