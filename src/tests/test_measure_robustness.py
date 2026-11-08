import json
import threading
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from biology import measure, operations
from biology.rules import evaluate
from kernel.utils import digest


class FakeClock:
    """A monotonic clock the stub measurement advances by hand."""

    def __init__(self, start=1000.0):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class RewardInputValidationTests(unittest.TestCase):
    def test_structure_content_mismatch_is_rejected_before_any_compute(self):
        from kernel.config import ROOT, load_context
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            (workspace / "seed.pdb").write_text((ROOT / "targets/pdl1/seed-complex.pdb").read_text())
            (workspace / "candidates.json").write_text(json.dumps([
                {"id": "cand-x", "sequence": "AAA", "structure_file": "seed.pdb"}]))
            with self.assertRaisesRegex(ValueError, "do not match"):
                operations.validate_reward_inputs(load_context("pdl1", workspace),
                                                {"candidates": "candidates.json"})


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

    def _inference(self, directory):
        """A Stage I result that clears every inference gate, so Stage G still runs."""
        return {"metrics": {name: 1.0 for name in measure.INFERENCE_RULES},
                "metric_models": {name: "AF3" for name in measure.INFERENCE_RULES},
                "artifact_provenance": {}, "design": directory / "design.pdb",
                "prediction": directory / "prediction.pdb", "geometry_target": {}}

    @staticmethod
    def _geometry(root, protocol, directory, design, prediction, geometry_target, cache_directory=None):
        return {name: 1.0 for name in measure.GEOMETRY_RULES}, {}

    def _cleared(self, batch):
        """A whole-batch Stage I result where every candidate clears the inference gates."""
        return [(candidate, directory, self._inference(directory)) for candidate, directory in batch]

    def _batch(self, fail=()):
        """An infer_batch stub: the ids in `fail` come back as an error, the rest cleared."""
        error = RuntimeError("Stub::from_four_points zero vector")

        def fake_batch(root, request, target, protocol, batch, af3_directory, cancel=None):
            return [(candidate, directory, error if candidate["id"] in fail else self._inference(directory))
                    for candidate, directory in batch]
        return fake_batch

    def _stub_infer(self, clock, seen, seconds):
        def fake_batch(root, request, target, protocol, batch, af3_directory, cancel=None):
            out = []
            for candidate, directory in batch:
                seen.append(candidate["id"])
                clock.advance(seconds)
                out.append((candidate, directory, self._inference(directory)))
            return out
        return fake_batch

    def test_one_crashing_candidate_does_not_kill_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            with patch("biology.measure.infer_batch", side_effect=self._batch(fail={"bad"})), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta
                result = measure.run(".", request, Path(tmp) / "metrics.json")

            by_id = {c["id"]: c for c in result["candidates"]}
            self.assertEqual(set(by_id["good"]["metrics"]),
                             measure.INFERENCE_RULES | measure.GEOMETRY_RULES)
            self.assertIn("Stub::from_four_points", by_id["bad"]["error"])
            self.assertEqual(by_id["bad"]["metrics"], {})

            report = evaluate(request["candidates"], result, request["reward"], 2, target=request["target"])
            self.assertEqual(report["candidates"][1]["status"], "incomplete")
            self.assertIsNone(report["pass_rate"])

    def test_candidates_are_folded_in_batches_not_one_process_each(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            request["candidates"] = [{"id": f"c{i}", "structure_file": "a.pdb", "sequence": "QVQLVESGG"}
                                     for i in range(measure.AF3_BATCH_SIZE * 2 + 1)]
            batches = []

            def fake_batch(root, req, target, protocol, batch, af3_directory, cancel=None):
                batches.append([candidate["id"] for candidate, _ in batch])
                return self._cleared(batch)

            with patch("biology.measure.infer_batch", side_effect=fake_batch), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                result = measure.run(".", request, Path(tmp) / "metrics.json")

            self.assertEqual([len(b) for b in batches],
                             [measure.AF3_BATCH_SIZE, measure.AF3_BATCH_SIZE, 1])
            self.assertEqual(len(result["candidates"]), measure.AF3_BATCH_SIZE * 2 + 1)

    def test_budget_stops_cleanly_and_the_next_call_resumes(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            output = Path(tmp) / "metrics.json"
            clock, seen = FakeClock(), []
            stub = self._stub_infer(clock, seen, 100.0)
            with patch("biology.measure.infer_batch", side_effect=stub), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta
                first = measure.run(".", request, output, budget_seconds=150)
                second = measure.run(".", request, output, budget_seconds=150)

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
            stub = self._stub_infer(clock, seen, 10.0)
            with patch("biology.measure.infer_batch", side_effect=stub), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta
                measure.run(".", request, output)
                with self.assertRaises(ValueError):
                    measure.run(".", dict(request, candidates=request["candidates"][:1]), output)
            self.assertEqual(seen, ["good", "bad"])

    def test_a_resumed_call_reuses_finished_candidates_and_keeps_errors_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            output = Path(tmp) / "metrics.json"
            clock, seen = FakeClock(), []

            def fail(root, request, target, protocol, batch, af3_directory, cancel=None):
                seen.extend(c["id"] for c, _ in batch)
                error = RuntimeError("Stub::from_four_points zero vector")
                return [(candidate, directory, error if candidate["id"] == "bad" else self._inference(directory))
                        for candidate, directory in batch]

            with patch("biology.measure.infer_batch", side_effect=fail), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta
                first = measure.run(".", request, output)
                second = measure.run(".", request, output)

            self.assertEqual(seen, ["good", "bad"])
            self.assertEqual(first["pending_candidates"], [])
            self.assertEqual(len(second["candidates"]), 2)
            by_id = {c["id"]: c for c in first["candidates"]}
            self.assertIn("Stub::from_four_points", by_id["bad"]["error"])

    def test_resume_keeps_a_recorded_error_instead_of_retrying_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            output = Path(tmp) / "metrics.json"
            clock, seen = FakeClock(), []

            def fail(root, request, target, protocol, batch, af3_directory, cancel=None):
                seen.extend(c["id"] for c, _ in batch)
                error = RuntimeError("AF3 crashed")
                return [(candidate, directory, error) for candidate, directory in batch]

            with patch("biology.measure.infer_batch", side_effect=fail), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta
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

    def test_a_failing_inference_gate_short_circuits_the_geometry_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            geometry_calls = []

            def fake_batch(root, req, target, protocol, batch, af3_directory, cancel=None):
                results = []
                for candidate, directory in batch:
                    inference = self._inference(directory)
                    if candidate["id"] == "bad":
                        inference["metrics"]["ipsae"] = 0.1
                    results.append((candidate, directory, inference))
                return results

            def fake_geometry(root, protocol, directory, design, prediction, geometry_target, cache_directory=None):
                geometry_calls.append(design)
                return {name: 1.0 for name in measure.GEOMETRY_RULES}, {}

            with patch("biology.measure.infer_batch", side_effect=fake_batch), \
                 patch("biology.measure.geometry_candidate", side_effect=fake_geometry), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                result = measure.run(".", request, Path(tmp) / "metrics.json")

            by_id = {c["id"]: c for c in result["candidates"]}
            self.assertNotIn("short_circuited", by_id["good"])
            self.assertEqual(set(by_id["good"]["metrics"]),
                             measure.INFERENCE_RULES | measure.GEOMETRY_RULES)
            self.assertEqual(by_id["bad"]["short_circuited"], "stage_i")
            self.assertEqual(set(by_id["bad"]["metrics"]), measure.INFERENCE_RULES)
            self.assertEqual(len(geometry_calls), 1)

    def test_parallel_geometry_pool_collects_every_survivor(self):
        """geometry_workers > 1 routes Stage G through the pool and loses nothing."""
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            request["toolbox"] = {"geometry_workers": 4}
            request["candidates"] = [{"id": f"c{i}", "structure_file": "a.pdb",
                                      "sequence": "QVQLVESGG"} for i in range(4)]
            submitted = []

            class FakeAsync:
                def __init__(self, fn, args):
                    self.value = fn(*args)

                def ready(self):
                    return True

                def get(self):
                    return self.value

            class FakePool:
                def apply_async(self, fn, args):
                    submitted.append(args[0])
                    return FakeAsync(fn, args)

                def close(self):
                    pass

                def join(self):
                    pass

                def terminate(self):
                    pass

            with patch("biology.measure.infer_batch", side_effect=self._batch()), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("biology.measure._geometry_pool", return_value=FakePool()), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                result = measure.run(".", request, Path(tmp) / "metrics.json")

            self.assertEqual(len(submitted), 4)
            self.assertEqual(len(result["candidates"]), 4)
            for candidate in result["candidates"]:
                self.assertEqual(set(candidate["metrics"]),
                                 measure.INFERENCE_RULES | measure.GEOMETRY_RULES)

    def test_parallel_geometry_short_circuits_without_the_pool(self):
        """A Stage I failure must not reach the pool even when it exists."""
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            request["toolbox"] = {"geometry_workers": 4}
            submitted = []

            def fake_batch(root, req, target, protocol, batch, af3_directory, cancel=None):
                results = []
                for candidate, directory in batch:
                    inference = self._inference(directory)
                    if candidate["id"] == "bad":
                        inference["metrics"]["ipsae"] = 0.1
                    results.append((candidate, directory, inference))
                return results

            class FakeAsync:
                def __init__(self, fn, args):
                    self.value = fn(*args)

                def ready(self):
                    return True

                def get(self):
                    return self.value

            class FakePool:
                def apply_async(self, fn, args):
                    submitted.append(args[0])
                    return FakeAsync(fn, args)

                def close(self):
                    pass

                def join(self):
                    pass

                def terminate(self):
                    pass

            with patch("biology.measure.infer_batch", side_effect=fake_batch), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("biology.measure._geometry_pool", return_value=FakePool()), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                result = measure.run(".", request, Path(tmp) / "metrics.json")

            by_id = {c["id"]: c for c in result["candidates"]}
            self.assertEqual(len(submitted), 1)
            self.assertEqual(by_id["bad"]["short_circuited"], "stage_i")
            self.assertEqual(set(by_id["bad"]["metrics"]), measure.INFERENCE_RULES)

    def test_cancellation_stops_feeding_the_queue_and_restores_handlers(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            request["candidates"] = [{"id": f"c{i}", "structure_file": "a.pdb", "sequence": "QVQLVESGG"}
                                     for i in range(measure.AF3_BATCH_SIZE + 2)]
            output = Path(tmp) / "metrics.json"
            clock, seen = FakeClock(), []
            cancel = threading.Event()

            def fake_batch(root, req, target, protocol, batch, af3_directory, cancel=None):
                seen.extend(c["id"] for c, _ in batch)
                clock.advance(1.0)
                cancel.set()
                return self._cleared(batch)

            with patch("biology.measure.install_cancellation", return_value=(cancel, {})), \
                 patch("biology.measure.restore_handlers") as restore, \
                 patch("biology.measure.infer_batch", side_effect=fake_batch), \
                 patch("biology.measure.geometry_candidate", side_effect=self._geometry), \
                 patch("biology.measure.time.monotonic", clock), \
                 patch("importlib.metadata.version", return_value="2026.29+releasequarterly.80a0635615"), \
                 patch("pyrosetta.init", create=True):
                import pyrosetta
                state = measure.run(".", request, output)

            self.assertEqual(len(seen), measure.AF3_BATCH_SIZE)
            self.assertEqual(state["pending_candidates"], ["c6", "c7"])
            restore.assert_called_once()

    def test_stage_partition_must_cover_the_reward_rules(self):
        with tempfile.TemporaryDirectory() as tmp:
            request = self._request(tmp)
            request["reward"]["rules"] = [rule for rule in request["reward"]["rules"]
                                          if rule["name"] != "clashes"]
            with self.assertRaises(ValueError):
                measure.check_configuration(request["calculator"], request["reward"],
                                            request["reward"]["measurement_protocol"])


if __name__ == "__main__":
    unittest.main()
