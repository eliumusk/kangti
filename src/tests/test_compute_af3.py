"""AF3-only GPU lease boundaries, with and without the shared compute pool."""
import contextlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from kernel.process import gpu_process


class GpuProcessTests(unittest.TestCase):
    def test_pooled_prediction_preserves_execution_provenance(self):
        class FakeClient:
            def run(self, request, **kwargs):
                self.request = request
                return {"id": "job-af3", "status": "completed",
                        "result": {"status": "completed", "host": "node-b", "gpu_index": 4,
                                   "gpu_uuid": "GPU-b",
                                   "process": {"status": "completed", "elapsed_seconds": 31.2}}}

        client = FakeClient()
        with patch("kernel.pool.ComputeClient.from_env", return_value=client):
            process = gpu_process("/data/fenyiliu/kangti", ["/bin/true"], ".", "logs", 30,
                                  lambda uuid: {"CUDA_VISIBLE_DEVICES": uuid or "",
                                                "HF_TOKEN": "not-for-worker"},
                                  gpus=[0], minimum_free_mb=1234)
        self.assertEqual(process["status"], "completed")
        self.assertEqual(process["host"], "node-b")
        self.assertEqual(process["gpu_index"], 4)
        self.assertEqual(process["compute_job_id"], "job-af3")
        self.assertNotIn("HF_TOKEN", client.request["environment"])
        self.assertEqual(client.request["minimum_free_mb"], 1234)

    def test_local_gpu_is_released_when_the_af3_process_ends(self):
        events = []
        @contextlib.contextmanager
        def lease(*args, **kwargs):
            events.append("acquired")
            yield 2
            events.append("released")

        def process(*args, **kwargs):
            events.append("inference")
            return {"status": "completed", "elapsed_seconds": 12.0}

        with tempfile.TemporaryDirectory() as raw, \
             patch("kernel.process.gpu_lease", side_effect=lease), \
             patch("kernel.process.run_process", side_effect=process), \
             patch("kernel.process.subprocess.check_output", return_value="GPU-test"):
            result = gpu_process(raw, ["/bin/true"], raw, Path(raw) / "logs", 20,
                                 lambda uuid: {"CUDA_VISIBLE_DEVICES": uuid}, gpus=[2])
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["gpu_index"], 2)
        self.assertEqual(events, ["acquired", "inference", "released"])


if __name__ == "__main__":
    unittest.main()
