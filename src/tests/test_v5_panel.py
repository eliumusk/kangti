import contextlib
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from biology.v5_panel import predict_shard, run
from utils import read_json, write_json


class V5PanelTests(unittest.TestCase):
    def test_shard_writes_model_seed_and_resumes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            request = root / "request.json"
            write_json(request, {"jobs": [], "reward": {}})
            calls = []

            def fake_process(argv, cwd, logs, timeout, env=None, cancel=None):
                calls.append(argv)
                payload = read_json(argv[argv.index("--request") + 1])
                self.assertEqual((payload["model"], payload["seed"]), ("boltz2", 42))
                output = Path(argv[argv.index("--output") + 1])
                write_json(output / "result.json", {"status": "completed", "model": "boltz2", "seed": 42})
                return {"status": "completed"}

            with patch("biology.v5_panel.gpu_lease", return_value=contextlib.nullcontext(0)), \
                    patch("biology.v5_panel.run_process", side_effect=fake_process):
                output = root / "run"
                predict_shard(root, request, output, "boltz2", 42, {"gpu_ids": [0], "minimum_free_gpu_mb": 1})
                predict_shard(root, request, output, "boltz2", 42, {"gpu_ids": [0], "minimum_free_gpu_mb": 1})
            self.assertEqual(len(calls), 1)

    def test_existing_output_cannot_change_its_request(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            request = output / "request.json"
            reward = read_json(Path(__file__).parents[1] / "biology/reward_v5.json")
            reward["version"] = "v5-test"
            first = {"reward": reward, "jobs": [{"id": "one"}]}
            write_json(request, first)
            write_json(output / "different.json", first | {"jobs": [{"id": "two"}]})
            with self.assertRaisesRegex(ValueError, "different V5 request"):
                run(output / "different.json", output, ["alphafold3"], [1], 1, 1)

    def test_measurement_streams_before_another_prediction_finishes(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            reward = read_json(Path(__file__).parents[1] / "biology/reward_v5.json")
            reward["version"] = "v5-test"
            job = {"id": "one", "sequence": "A", "source_structure_sha256": "test",
                   "protocol": {"rosetta_seed": 7}}
            request = output / "request.json"
            write_json(request, {"reward": reward, "jobs": [job]})
            measured = threading.Event()

            def fake_predict(root, request_path, run_output, model, seed, config, cancel):
                if model == "boltz2" and not measured.wait(2):
                    raise RuntimeError("measurement did not overlap prediction")
                path = run_output / "predictions" / model / f"seed-{seed}/result.json"
                write_json(path, {"status": "completed", "model": model, "seed": seed,
                                  "representatives": [{"id": "one", "model": model, "seed": seed}]})
                return path

            def fake_measure(root, row, measured_job, run_output, calculator):
                measured.set()
                path = run_output / "measurements/one" / row["model"] / f"seed-{row['seed']}/result.json"
                write_json(path, {"id": "one", "model": row["model"], "seed": row["seed"],
                                  "status": "completed", "metrics": {}})
                return read_json(path)

            with patch("biology.v5_panel._geometry_init"), \
                    patch("biology.v5_panel.predict_shard", side_effect=fake_predict), \
                    patch("biology.v5_panel.measure_one", side_effect=fake_measure):
                result = run(request, output, ["alphafold3", "boltz2"], [11], 2, 1)
            self.assertTrue(measured.is_set())
            self.assertEqual(result["errors"], [])
            self.assertEqual(result["execution_mode"], "stream_predictions_to_bounded_geometry_workers")
            self.assertGreater(result["elapsed_seconds"], 0)
            self.assertEqual(result["candidates"][0]["status"], "incomplete")


if __name__ == "__main__":
    unittest.main()
