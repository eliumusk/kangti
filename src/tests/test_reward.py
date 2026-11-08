import copy
import unittest

from biology.rules import evaluate
from kernel.utils import digest


class RewardTests(unittest.TestCase):
    def setUp(self):
        self.reward = {"version": "test-v1", "contract_version": 2, "rules": [
            {"name": "confidence", "op": "ge", "threshold": 0.8, "model": "AF3"},
            {"name": "hotspot", "op": "eq", "threshold": True}]}
        self.target = {"id": "fixture", "chain_sequences": {"A": "ACD"}}
        self.candidates = [{"id": "a"}, {"id": "b"}]
        self.metrics = {"reward_version": "test-v1", "provenance": self.provenance(),
                        "candidates": [
                            {"id": "a", "metrics": {"confidence": 0.9, "hotspot": True}, "metric_models": {"confidence": "AF3"}},
                            {"id": "b", "metrics": {"confidence": 0.7, "hotspot": True}, "metric_models": {"confidence": "AF3"}}]}

    def provenance(self):
        """A report is only comparable when it is bound to its inputs."""
        return {"evaluator": "fixture", "version": "1", "candidate_sha256": digest(self.candidates),
                "reward_sha256": digest(self.reward), "target_sha256": digest(self.target)}

    def score(self):
        # Tests mutate the inputs, so re-bind the report to them before scoring.
        self.metrics["provenance"] = self.provenance()
        return evaluate(self.candidates, self.metrics, self.reward, 2, self.target)

    def test_all_gates_and_full_denominator(self):
        result = self.score()
        self.assertEqual(result["pass_rate"], 0.5)
        self.assertEqual(result["candidates"][1]["failed_rules"], ["confidence"])
        self.assertEqual(result["candidates"][1]["checks"]["confidence"]["threshold"], 0.8)

    def test_missing_metric_is_incomplete_not_pass(self):
        del self.metrics["candidates"][1]["metrics"]["confidence"]
        result = self.score()
        self.assertIsNone(result["pass_rate"])
        self.assertEqual(result["evaluated_count"], 1)

    def test_fewer_submissions_do_not_inflate_success(self):
        self.candidates.pop()
        self.metrics["candidates"].pop()
        self.assertIsNone(self.score()["pass_rate"])

    def test_nonfinite_and_boolean_numeric_are_unavailable(self):
        for bad in [float("nan"), float("inf"), True, "0.9"]:
            self.metrics["candidates"][0]["metrics"]["confidence"] = bad
            self.assertEqual(self.score()["candidates"][0]["status"], "incomplete")

    def test_numeric_one_is_not_boolean_true(self):
        self.metrics["candidates"][0]["metrics"]["hotspot"] = 1
        self.assertEqual(self.score()["candidates"][0]["status"], "incomplete")

    def test_other_structure_model_is_not_comparable(self):
        self.metrics["candidates"][0]["metric_models"]["confidence"] = "Boltz-2"
        self.assertEqual(self.score()["candidates"][0]["status"], "incomplete")

    def test_wrong_numeric_scale_is_unavailable(self):
        self.reward["rules"][0].update(minimum=0, maximum=1)
        self.metrics["candidates"][0]["metrics"]["confidence"] = 90
        self.assertEqual(self.score()["candidates"][0]["checks"]["confidence"]["reason"], "outside_metric_scale")

    def test_version_mismatch_is_rejected(self):
        self.metrics["reward_version"] = "changed-v2"
        with self.assertRaises(ValueError):
            self.score()

    def test_duplicate_and_unknown_ids_are_rejected(self):
        self.metrics["candidates"][1]["id"] = "a"
        with self.assertRaises(ValueError):
            self.score()
        self.metrics["candidates"][1]["id"] = "z"
        with self.assertRaises(ValueError):
            self.score()

    def test_duplicate_sequences_are_rejected(self):
        for candidate in self.candidates:
            candidate["sequence"] = "ACDEFG"
        with self.assertRaises(ValueError):
            self.score()

    def test_short_circuit_fails_without_looking_like_missing_data(self):
        # `clashes` stands in for a geometry-stage gate the funnel never reached.
        self.reward["rules"].append({"name": "clashes", "op": "lt", "threshold": 1})
        self.metrics["candidates"] = [
            {"id": "a", "metrics": {"confidence": 0.9, "hotspot": True, "clashes": 0},
             "metric_models": {"confidence": "AF3"}},
            {"id": "b", "metrics": {"confidence": 0.7, "hotspot": True},
             "metric_models": {"confidence": "AF3"}, "short_circuited": "stage_i"}]
        result = self.score()
        second = result["candidates"][1]
        self.assertEqual(second["status"], "fail")
        self.assertEqual(second["failed_rules"], ["confidence"])
        self.assertEqual(second["not_evaluated_rules"], ["clashes"])
        self.assertEqual(second["checks"]["clashes"]["status"], "not_evaluated")
        self.assertEqual(result["short_circuit_counts"], {"stage_i": 1})
        # A short-circuited batch is complete, not "missing data": it still scores.
        self.assertTrue(result["complete_batch"])
        self.assertEqual(result["pass_rate"], 0.5)

    def test_a_fully_short_circuited_panel_still_scores(self):
        self.reward["rules"].append({"name": "clashes", "op": "lt", "threshold": 1})
        self.metrics["candidates"] = [
            {"id": "a", "metrics": {"confidence": 0.7, "hotspot": True},
             "metric_models": {"confidence": "AF3"}, "short_circuited": "stage_i"},
            {"id": "b", "metrics": {"confidence": 0.6, "hotspot": True},
             "metric_models": {"confidence": "AF3"}, "short_circuited": "stage_i"}]
        result = self.score()
        self.assertEqual(result["evaluated_count"], 2)
        self.assertEqual(result["passed_count"], 0)
        self.assertEqual(result["pass_rate"], 0.0)
        self.assertEqual(result["short_circuit_counts"], {"stage_i": 2})


if __name__ == "__main__":
    unittest.main()
