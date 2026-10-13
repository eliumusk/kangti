import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from biology import measure
from biology.rules import evaluate


class MeasureRobustnessTests(unittest.TestCase):
    def _request(self, tmp):
        workspace = Path(tmp) / "ws"
        workspace.mkdir()
        (workspace / "a.pdb").write_text("x")
        (workspace / "b.pdb").write_text("x")
        reward = json.loads((Path(__file__).resolve().parents[1] / "biology/reward.json").read_text())
        reward["version"] = "test-v1"
        protocol = {
            "predictor": "AF3", "sample_selection": "best", "relax_mode": "single",
            "msa_mode": "none", "templates": "none", "ipsae_pae_cutoff": 10,
            "ipsae_distance_cutoff": 10, "rosetta_seed": 42,
        }
        reward["measurement_protocol"] = protocol
        cfg = {"definition_revision": measure.DEFINITION_REVISION,
               "pyrosetta_version": "2026.29+releasequarterly.80a0635615",
               "ipsae": {"pae_cutoff": 10, "distance_cutoff": 10},
               "af3_commit": "x", "af3_weights": {"sha256": "y"}}
        return {"calculator": cfg, "reward": reward, "target": {"id": "t"},
                "workspace": str(workspace),
                "candidates": [{"id": "good", "structure_file": "a.pdb", "sequence": "QVQLVESGG"},
                               {"id": "bad", "structure_file": "b.pdb", "sequence": "EVQLVESGGGL"}]}

    def test_one_crashing_candidate_does_not_kill_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)

            def fake_measure(root, req, target, protocol, candidate, directory):
                if candidate["id"] == "bad":
                    raise RuntimeError("Stub::from_four_points zero vector")
                return {"id": candidate["id"], "metrics": {"clashes": 0},
                        "metric_models": {}, "artifact_provenance": {}}

            with patch("biology.measure.measure_candidate", side_effect=fake_measure), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta  # noqa: F401  (host biology env has it)
                result = measure.run(".", request, Path(tmp) / "metrics.json")

            by_id = {c["id"]: c for c in result["candidates"]}
            self.assertEqual(by_id["good"]["metrics"], {"clashes": 0})
            self.assertIn("Stub::from_four_points", by_id["bad"]["error"])
            self.assertEqual(by_id["bad"]["metrics"], {})

            # evaluate 侧：出错候选被判 incomplete，不影响其他候选计分
            report = evaluate(request["candidates"], result, request["reward"], 2, target=request["target"])
            self.assertEqual(report["candidates"][1]["status"], "incomplete")
            self.assertIsNone(report["pass_rate"])


if __name__ == "__main__":
    unittest.main()
