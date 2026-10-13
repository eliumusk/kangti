import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from biology import measure, operations
from biology.rules import evaluate
from utils import digest


class FakeClock:
    """A monotonic clock the stub measurement advances by hand."""

    def __init__(self, start=1000.0):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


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


    def _stub_measurement(self, clock, seen, seconds):
        def fake_measure(root, request, target, protocol, candidate, directory):
            directory.mkdir(parents=True, exist_ok=True)
            seen.append(candidate["id"])
            clock.advance(seconds)
            return {"id": candidate["id"], "metrics": {"clashes": 0}, "metric_models": {}, "artifact_provenance": {}}
        return fake_measure

    def test_budget_stops_cleanly_and_the_next_call_resumes(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            output = Path(tmp) / "metrics.json"
            clock, seen = FakeClock(), []
            stub = self._stub_measurement(clock, seen, 100.0)
            with patch("biology.measure.measure_candidate", side_effect=stub), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta  # noqa: F401  (host biology env has it)
                first = measure.run(".", request, output, budget_seconds=150)
                second = measure.run(".", request, output, budget_seconds=150)

            # 第一条候选花 100s，剩 50s 装不下第二条，于是干净收尾而不是被硬超时杀掉
            self.assertEqual(seen, ["good", "bad"])
            self.assertEqual(first["pending_candidates"], ["bad"])
            self.assertEqual([c["id"] for c in first["candidates"]], ["good"])
            self.assertEqual(second["pending_candidates"], [])
            self.assertEqual([c["id"] for c in second["candidates"]], ["good", "bad"])

    def test_one_output_directory_cannot_mix_two_different_panels(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            output = Path(tmp) / "metrics.json"
            clock, seen = FakeClock(), []
            stub = self._stub_measurement(clock, seen, 10.0)
            with patch("biology.measure.measure_candidate", side_effect=stub), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta  # noqa: F401
                measure.run(".", request, output)
                with self.assertRaises(ValueError):
                    measure.run(".", dict(request, candidates=request["candidates"][:1]), output)
            self.assertEqual(seen, ["good", "bad"])

    def test_a_resumed_call_reuses_finished_candidates_and_keeps_errors_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            output = Path(tmp) / "metrics.json"
            clock, seen = FakeClock(), []

            def fail(root, req, target, protocol, candidate, directory):
                directory.mkdir(parents=True, exist_ok=True)
                seen.append(candidate["id"])
                if candidate["id"] == "bad":
                    raise RuntimeError("Stub::from_four_points zero vector")
                return {"id": candidate["id"], "metrics": {"clashes": 0}, "metric_models": {}, "artifact_provenance": {}}

            with patch("biology.measure.measure_candidate", side_effect=fail), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta  # noqa: F401
                first = measure.run(".", request, output)
                second = measure.run(".", request, output)

            self.assertEqual(seen, ["good", "bad"])  # 第二次一个候选都没重算
            self.assertEqual(first["pending_candidates"], [])
            self.assertEqual(len(second["candidates"]), 2)
            by_id = {c["id"]: c for c in first["candidates"]}
            self.assertIn("Stub::from_four_points", by_id["bad"]["error"])

    def test_resume_keeps_a_recorded_error_instead_of_retrying_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            output = Path(tmp) / "metrics.json"
            clock, seen = FakeClock(), []

            def fail(root, req, target, protocol, candidate, directory):
                directory.mkdir(parents=True, exist_ok=True)
                seen.append(candidate["id"])
                raise RuntimeError("AF3 crashed")

            with patch("biology.measure.measure_candidate", side_effect=fail), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta  # noqa: F401
                first = measure.run(".", request, output)
                second = measure.run(".", request, output)

            self.assertEqual(seen, ["good", "bad"])
            self.assertEqual(second["pending_candidates"], [])
            self.assertEqual(len(second["candidates"]), 2)

    def test_reward_reports_pending_candidates_and_forwards_the_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "ws"
            workspace.mkdir()
            (workspace / "a.pdb").write_text("x")
            candidates = [{"id": "one", "structure_file": "a.pdb", "sequence": "QVQLVESGG"}]
            (workspace / "panel.json").write_text(json.dumps(candidates))
            reward = json.loads((Path(__file__).resolve().parents[1] / "biology/reward.json").read_text())
            reward["version"] = "test-v1"
            target = {"id": "t"}
            context = {"root": ".", "target": target, "reward": reward, "workspace": str(workspace),
                       "calculator": {}, "toolbox": {}}
            captured = {}

            def fake_run(root, request, output, budget_seconds=None):
                captured["budget"] = budget_seconds
                return {"reward_version": "test-v1", "candidates": [], "pending_candidates": ["one"],
                        "provenance": {"evaluator": "germinal-af3-live", "version": "1.0.0",
                                       "definition_revision": measure.DEFINITION_REVISION,
                                       "prediction_executed": True, "candidate_sha256": digest(candidates),
                                       "target_sha256": digest(target), "reward_sha256": digest(reward)}}

            output = Path(tmp) / "reward-01"
            output.mkdir()
            with patch("biology.measure.run", side_effect=fake_run):
                report = operations.reward(context, {"candidates": "panel.json", "budget_seconds": 3480}, output)

            self.assertEqual(captured["budget"], 3480)
            self.assertFalse(report["measurement_complete"])
            self.assertEqual(report["pending_candidates"], ["one"])
            self.assertEqual(report["expected_count"], 1)
            self.assertIsNone(report["pass_rate"])


if __name__ == "__main__":
    unittest.main()
