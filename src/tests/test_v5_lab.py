import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from lab.evaluation import EvaluationService
from lab.launch import prepare_campaign
from lab.reward_evaluator import RewardEvaluator
from lab.v5_reward_evaluator import V5RewardEvaluator, evaluator_for
from settings import load_context
from utils import file_hash, read_json, write_json


class V5LabTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = prepare_campaign(SimpleNamespace(root=self.root, target="isg15-v5",
            site="isg15-vhh-exploration", cold_start=True, history=[], kind="experiment"))

    def tearDown(self):
        self.temporary.cleanup()

    def test_shadow_target_loads_expert_thresholds_without_anchor_overrides(self):
        context = load_context("isg15-v5", self.root, "isg15-vhh-exploration")
        reward = context["reward"]
        self.assertEqual(reward["config_name"], "reward_v5")
        self.assertEqual(reward["version"], "zcx-v5-ensemble-shadow-20261103")
        by_name = {rule["name"]: rule for rule in reward["rules"]}
        self.assertEqual(by_name["ipsae"]["threshold"], 0.7)
        self.assertEqual(by_name["pdockq2"]["threshold"], 0.49)
        self.assertTrue(by_name["external_iptm"]["advisory"])
        self.assertNotIn("anchored", by_name["ipsae"])

    def test_launch_freezes_reward_version_ruleset_and_input_hash(self):
        context = self.lab.workspace.context()
        target = context["target"]
        self.assertEqual(target["reward_version"], "zcx-v5-ensemble-shadow-20261103")
        self.assertEqual(target["reward_ruleset"], "v5")
        self.assertEqual(target["target_json_sha256"],
                         file_hash(Path("targets/isg15-v5/target.json")))
        self.assertTrue(context["cold_start"])
        self.assertEqual(context["history"], [])

    def test_v5_prompt_does_not_describe_v4_as_the_gate(self):
        from lab.launch import build_prompt
        prompt = build_prompt(self.lab, "task")
        self.assertIn("V5 evaluation verdict", prompt)
        self.assertNotIn("V4 的 evaluation verdict 才是门", prompt)
        self.assertIn('"reward_ruleset": "v5"', prompt)

    def test_factory_preserves_legacy_reward_evaluator(self):
        with tempfile.TemporaryDirectory() as temporary:
            from lab import Lab
            legacy = Lab.initialize(Path(temporary) / "legacy", "cfl1", "cfl1-vhh-exploration")
            self.assertIsInstance(evaluator_for(legacy), RewardEvaluator)
        self.assertIsInstance(evaluator_for(self.lab), V5RewardEvaluator)

    def test_v5_result_binds_to_journal_with_version_and_review(self):
        experiment = self.lab.start_experiment("interface test")
        (self.root / "pose.pdb").write_text("ATOM\n")
        candidate = self.lab.register_candidates(experiment.id, [{
            "sequence": "ACDE", "structure_file": "pose.pdb"}])[0]
        calls = {}

        def fake_prepare(source, output):
            payload = read_json(source)
            self.assertEqual(payload["reward"]["version"], "zcx-v5-ensemble-shadow-20261103")
            self.assertEqual(payload["candidates"][0]["id"], candidate.id)
            return {"reward": payload["reward"]}

        def fake_run(request, output, models, seeds, workers, geometry_workers):
            calls.update(models=models, seeds=seeds)
            result = {"reward_version": "zcx-v5-ensemble-shadow-20261103",
                      "reward_sha256": "test-reward-hash", "errors": [],
                      "prediction_provenance": {}, "candidates": [{
                          "id": candidate.id, "status": "review", "support_models": 2,
                          "bad_models": 0, "incomplete_models": [],
                          "hotspot_seed_consistency": 0.8, "models": []}]}
            write_json(output / "summary.json", result)
            return result

        evaluator = V5RewardEvaluator(self.lab)
        with patch("biology.v5_panel.prepare", side_effect=fake_prepare), \
                patch("biology.v5_panel.run", side_effect=fake_run):
            result = EvaluationService(self.lab, evaluator).evaluate(experiment.id, [candidate.id])[0]
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.verdict, "review")
        self.assertEqual(result.protocol, "fixed-reward-v5[isg15-v5/isg15-vhh-exploration]")
        self.assertEqual(result.artifacts["reward_version"], "zcx-v5-ensemble-shadow-20261103")
        self.assertEqual(result.artifacts["reward_sha256"], "test-reward-hash")
        self.assertEqual(len(calls["models"]), 5)
        self.assertEqual(len(calls["seeds"]), 5)
        reopened = prepare_campaign(SimpleNamespace(root=self.root, target="isg15-v5",
            site="isg15-vhh-exploration", cold_start=True, history=[], kind="experiment"))
        self.assertEqual(reopened.memory.evaluations[result.id].verdict, "review")
    def test_prepare_preserves_shadow_target_version(self):
        from scripts.reward_v5_panel import prepare
        context = load_context("isg15-v5", self.root, "isg15-vhh-exploration")
        (self.root / "pose.pdb").write_text("ATOM\n")
        context["candidates"] = [{"id": "candidate", "sequence": "ACDE", "structure_file": "pose.pdb"}]
        source = self.root / "source.json"
        write_json(source, context)
        with patch("biology.measure.validate_design", return_value=[]), \
                patch("biology.v5_panel.number_sequence", return_value={"cdr_positions": [1], "cdr3_positions": [1]}):
            result = prepare(source, self.root / "prepared")
        self.assertEqual(result["reward"]["version"], context["reward"]["version"])


if __name__ == "__main__":
    unittest.main()
