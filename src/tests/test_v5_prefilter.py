import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from biology.v5_prefilter import METRIC_NAMES, measure_candidate, screen, screen_seed
from utils import file_hash, read_json, write_json


class V5PrefilterTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.protocol = {"af3_seeds": [11, 12, 13, 14, 15], "metric_rounding_decimals": 4}
        self.job = {"id": "candidate", "sequence": "S", "protocol": self.protocol,
                    "target": {"chain_sequences": {"A": "AG"}}}
        self.reward = read_json(Path("src/biology/reward_v5.json"))
        self.reward["version"] = "test-v5"
        self.request = {"root": str(self.root), "jobs": [self.job], "reward": self.reward}
        self.request_path = self.root / "request.json"
        write_json(self.request_path, self.request)
        self.paths = {name: self.root / name for name in ("structure", "full_data", "summary")}
        for name, path in self.paths.items():
            write_json(path, {}) if name in ("full_data", "summary") else path.write_text("test")
        self.row = {"id": "candidate", "model": "alphafold3", "seed": 11,
                    "paths": {name: str(path) for name, path in self.paths.items()},
                    "path_sha256": {name: file_hash(path) for name, path in self.paths.items()},
                    "ranking": [{"seed": "11", "sample": "0"}]}

    def tearDown(self):
        self.temporary.cleanup()

    def test_seed_is_fixed_first_and_cannot_vary_by_candidate(self):
        self.assertEqual(screen_seed(self.request), 11)
        with self.assertRaisesRegex(ValueError, "share"):
            screen_seed(self.request | {"jobs": [self.job, self.job | {"id": "two", "protocol": self.protocol | {"af3_seeds": [12, 11, 13, 14, 15]}}]})

    def test_candidate_metrics_are_advisory_not_a_v5_verdict(self):
        confidence = {"external_plddt": 0.8, "external_pae": 5.0, "external_iptm": 0.7, "external_ptm": 0.75}
        calculator = {"ipsae": {}}
        with patch("biology.v5_prefilter._validate_representative", return_value=(self.paths, {})), \
                patch("biology.v5_prefilter.confidence_metrics", return_value=(confidence, {})), \
                patch("biology.v5_prefilter.calculate_ipsae", return_value=({"ipsae": 0.65, "pdockq2": 0.4}, {"selected_row": {}})):
            row = measure_candidate(self.root, self.request, self.job, self.row, 11, calculator, self.root / "screen")
        self.assertEqual(row["status"], "completed")
        self.assertEqual(row["decision"], "advisory")
        self.assertFalse(row["full_v5_evaluated"])
        self.assertNotIn("verdict", row)
        self.assertEqual(set(row["metrics"]), set(METRIC_NAMES))
        self.assertEqual(row["seed"], 11)

    def test_replay_uses_matching_af3_seed_without_starting_gpu(self):
        source = self.root / "source"
        prediction = source / "predictions/alphafold3/seed-11/result.json"
        attempt = prediction.parent / "attempt-01"
        structure = attempt / "native/model.cif"
        structure.parent.mkdir(parents=True)
        structure.write_text("test")
        row = self.row | {"paths": self.row["paths"] | {"structure": str(structure)}}
        write_json(attempt / "request.json", self.request | {"model": "alphafold3", "seed": 11})
        write_json(prediction, {"status": "completed", "model": "alphafold3", "seed": 11,
                                "model_version": "test-af3", "parameters": {"seed": 11},
                                "representatives": [row]})
        completed = {"id": "candidate", "status": "completed", "decision": "advisory",
                     "full_v5_evaluated": False, "metrics": {}}
        with patch("biology.v5_panel.predict_shard", side_effect=AssertionError("must not start GPU")), \
                patch("biology.v5_prefilter.measure_candidate", return_value=completed):
            result = screen(self.request_path, self.root / "output", source, config={"calculator": {}})
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["seed"], 11)
        self.assertEqual(result["prediction_result_sha256"], file_hash(prediction))
        self.assertEqual(result["prediction_provenance"]["model_version"], "test-af3")
        self.assertFalse(result["candidates"][0]["full_v5_evaluated"])
        self.assertNotEqual(result["screen_version"], self.reward["version"])
        write_json(attempt / "request.json", self.request | {"model": "alphafold3", "seed": 11,
                   "jobs": [self.job | {"protocol": self.protocol | {"templates": "unexpected"}}]})
        with self.assertRaisesRegex(ValueError, "different target or protocol"):
            screen(self.request_path, self.root / "other-output", source, config={"calculator": {}})

    def test_missing_representative_is_incomplete_not_rejected(self):
        source = self.root / "source"
        write_json(source / "predictions/alphafold3/seed-11/result.json",
                   {"status": "completed", "model": "alphafold3", "seed": 11, "representatives": []})
        result = screen(self.request_path, self.root / "output", source, config={"calculator": {}})
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["candidates"][0]["status"], "incomplete")
        self.assertNotEqual(result["candidates"][0].get("decision"), "reject")


if __name__ == "__main__":
    unittest.main()
