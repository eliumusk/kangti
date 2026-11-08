"""Resident workers reuse one model without sharing per-request output state."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from compute.resident import ResidentProcess, build_resident
from compute.worker import GpuWorker


def _recording_resident(model, gpu_uuid):
    def predict(payload):
        Path(payload["result"]).write_text(json.dumps({"pid": os.getpid()}), encoding="utf-8")
    return predict


class ResidentWorkerTests(unittest.TestCase):
    def test_one_resident_process_serves_multiple_recorded_jobs(self):
        info = {"gpu_uuid": "GPU-test", "utilization_gpu": 0,
                "free_mb": 24000, "memory_used_mb": 100}

        def process_factory(model, gpu_uuid):
            return ResidentProcess(model, gpu_uuid, builder=_recording_resident)

        with tempfile.TemporaryDirectory() as raw, \
             patch("compute.worker.gpu_info", return_value=info), \
             patch("compute.worker.ResidentProcess", side_effect=process_factory):
            worker = GpuWorker(None, "test-host", 2, resident_model="esmfold2")
            try:
                pids = []
                for index in range(2):
                    directory = Path(raw) / str(index)
                    directory.mkdir()
                    result_path = directory / "result.json"
                    job = {"id": f"job-{index}", "request": {
                        "kind": "resident", "payload": {"result": str(result_path)},
                        "cwd": raw, "log_dir": str(directory / "logs"),
                    }}
                    result = worker.execute(job)
                    self.assertEqual(result["status"], "completed")
                    pids.append(json.loads(result_path.read_text())["pid"])
                    process = json.loads((directory / "logs/process.json").read_text())
                    self.assertEqual(process["status"], "completed")
                self.assertEqual(len(set(pids)), 1)
                self.assertNotEqual(pids[0], os.getpid())
                self.assertIn("esmfold2-resident", worker.capabilities)
            finally:
                worker.predictor.close()

    def test_esm_builder_loads_once_and_reuses_the_predict_function(self):
        with patch("compute.esmfold2_resident.environment", return_value={}), \
             patch("compute.esmfold2_resident.load_model", return_value=object()) as load, \
             patch("kernel.utils.read_json", side_effect=lambda value: value), \
             patch("compute.esmfold2_resident.predict") as predict:
            predictor = build_resident("esmfold2", "GPU-test")
            predictor({"request": "one.json", "result": "one-result.json"})
            predictor({"request": "two.json", "result": "two-result.json"})
            self.assertEqual(load.call_count, 1)
            self.assertEqual(predict.call_count, 2)
            self.assertEqual(predict.call_args_list[0].args[:2], ("one.json", "one-result.json"))
            self.assertEqual(predict.call_args_list[1].args[:2], ("two.json", "two-result.json"))


if __name__ == "__main__":
    unittest.main()
