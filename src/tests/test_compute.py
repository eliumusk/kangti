"""Tool-level scheduling contracts and a real local worker round trip."""
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from kernel.pool import ComputeClient
from compute.controller import ComputeError, Controller, serve
from compute.worker import GpuWorker
import kernel.step as step


class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.controller = Controller()
        self.controller.register({"worker_id": "worker-a", "host": "node-a", "gpu_index": 0,
                                  "gpu_uuid": "GPU-a", "capabilities": ["process", "mol1"]})

    def test_job_goes_to_capable_idle_worker_only_once(self):
        job = self.controller.submit({"id": "job-a", "requires": ["mol1"]})
        self.assertEqual(job["status"], "queued")
        leased = self.controller.lease("worker-a")
        self.assertEqual(leased["id"], "job-a")
        with self.assertRaisesRegex(ComputeError, "busy worker"):
            self.controller.lease("worker-a")
        result = {"status": "completed", "process": {"elapsed_seconds": 1}}
        done = self.controller.complete("worker-a", "job-a", leased["lease_id"], result)
        self.assertEqual(done["status"], "completed")
        self.assertEqual(self.controller.job("job-a")["result"], result)
        self.assertIs(self.controller.submit({"id": "job-a", "requires": ["mol1"]}), done)

    def test_incompatible_worker_waits(self):
        self.controller.submit({"id": "job-a", "requires": ["chai"]})
        self.assertIsNone(self.controller.lease("worker-a"))

    def test_lease_ownership_is_checked(self):
        self.controller.submit({"id": "job-a"})
        leased = self.controller.lease("worker-a")
        with self.assertRaisesRegex(ComputeError, "active job lease"):
            self.controller.complete("worker-a", "job-a", "wrong", {"status": "completed"})
        with self.assertRaisesRegex(ComputeError, "another job"):
            self.controller.lease("worker-a")

    def test_completion_retry_is_idempotent_for_the_same_lease(self):
        self.controller.submit({"id": "job-a"})
        leased = self.controller.lease("worker-a")
        result = {"status": "completed", "process": {"elapsed_seconds": 1}}
        done = self.controller.complete("worker-a", "job-a", leased["lease_id"], result)
        self.assertIs(self.controller.complete("worker-a", "job-a", leased["lease_id"], result), done)
        self.assertEqual(done["status"], "completed")

    def test_pending_cancellation_never_reaches_gpu(self):
        self.controller.submit({"id": "job-a", "requires": ["chai"]})
        self.assertEqual(self.controller.cancel("job-a")["status"], "cancelled")
        self.assertIsNone(self.controller.lease("worker-a"))

    def test_only_explicitly_shared_workers_can_share_a_gpu(self):
        with self.assertRaisesRegex(ComputeError, "already owned"):
            self.controller.register({"worker_id": "worker-b", "host": "node-a", "gpu_index": 0,
                                      "gpu_uuid": "GPU-a", "capabilities": ["mol1-resident"]})
        self.controller.deregister("worker-a")
        self.controller.register({"worker_id": "worker-shared-a", "host": "node-a", "gpu_index": 0,
                                  "gpu_uuid": "GPU-a", "capabilities": ["mol1-resident"],
                                  "share_group": "mol1-packed"})
        self.controller.register({"worker_id": "worker-shared-b", "host": "node-a", "gpu_index": 0,
                                  "gpu_uuid": "GPU-a", "capabilities": ["mol1-resident"],
                                  "share_group": "mol1-packed"})

    def test_deregister_releases_gpu_immediately(self):
        self.controller.deregister("worker-a")
        self.controller.register({"worker_id": "worker-b", "host": "node-a", "gpu_index": 0,
                                  "gpu_uuid": "GPU-a", "capabilities": ["process"]})
        self.assertEqual(self.controller.workers["worker-a"]["state"], "offline")

    def test_dead_worker_is_lost_not_silently_run_twice(self):
        self.controller.submit({"id": "job-a"})
        self.controller.lease("worker-a")
        self.controller.workers["worker-a"]["last_seen"] -= 50
        status = self.controller.status()
        self.assertEqual(status["jobs"], {"lost": 1})
        self.assertEqual(status["workers"][0]["state"], "offline")
        reply = self.controller.heartbeat("worker-a")
        self.assertEqual(reply, {"job_id": "job-a", "cancel": True})


class HttpWorkerTests(unittest.TestCase):
    def test_http_worker_executes_real_recorded_process(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            controller = Controller()
            server = serve(controller, ("127.0.0.1", 0), "test-token")
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            info = {"gpu_uuid": "GPU-test", "utilization_gpu": 0,
                    "free_mb": 24000, "memory_used_mb": 0}
            try:
                with patch("compute.worker.gpu_info", return_value=info):
                    worker = GpuWorker(ComputeClient(f"http://127.0.0.1:{port}", "test-token"),
                                       "test-host", 0)
                    worker_thread = threading.Thread(target=worker.run, daemon=True)
                    worker_thread.start()
                    client = ComputeClient(f"http://127.0.0.1:{port}", "test-token")
                    deadline = threading.Event()
                    job = client.run({
                        "argv": [sys.executable, "-c", "from pathlib import Path; Path('answer.txt').write_text('ok')"],
                        "cwd": raw, "log_dir": str(root / "logs"),
                        "environment": {}, "timeout_seconds": 10,
                    }, timeout=20)
                    self.assertEqual(job["status"], "completed", job)
                    self.assertEqual((root / "answer.txt").read_text(), "ok")
                    self.assertEqual(json.loads((root / "logs/process.json").read_text())["status"], "completed")
                    worker.shutdown()
                    worker_thread.join(timeout=10)
                    self.assertFalse(worker_thread.is_alive())
            finally:
                server.shutdown()
                server.server_close()
                thread.join()


class StepComputeTests(unittest.TestCase):
    def test_pool_file_alias_is_supported(self):
        from kernel.pool import ComputeClient
        with tempfile.TemporaryDirectory() as raw:
            token = Path(raw) / "token"
            token.write_text("test-token")
            with patch.dict("os.environ", {"KANGTI_COMPUTE_ENDPOINT": "http://controller",
                                          "KANGTI_POOL_FILE": str(token)}):
                client = ComputeClient.from_env()
            self.assertEqual(client.endpoint, "http://controller")
            self.assertEqual(client.token, "test-token")

    def test_pooled_step_sanitizes_environment_and_preserves_record(self):
        class FakeClient:
            def run(self, request, **kwargs):
                self.request = request
                return {"id": "job-test", "submitted_at": "now", "status": "completed",
                        "result": {"status": "completed", "host": "node-b", "gpu_index": 3,
                                   "gpu_uuid": "GPU-b", "process": {"status": "completed"}}}

        client = FakeClient()
        with tempfile.TemporaryDirectory() as raw:
            with patch("kernel.pool.ComputeClient.from_env", return_value=client), \
                 patch("kernel.step.gpu_lease", side_effect=AssertionError("must not use local lease")):
                record, _ = step.run(raw, Path(raw) / "output", ["/bin/true"],
                                     lambda _: {"PATH": "/bin", "DAWNFM_API_KEY": "no",
                                                "SSH_AUTH_SOCK": "no", "HF_TOKEN": "no"},
                                     timeout=10, gpus=[0], record={"tool": "mol1"})
            self.assertEqual(record["host"], "node-b")
            self.assertEqual(record["gpu_index"], 3)
            self.assertNotIn("DAWNFM_API_KEY", client.request["environment"])
            self.assertNotIn("SSH_AUTH_SOCK", client.request["environment"])
            self.assertNotIn("HF_TOKEN", client.request["environment"])
            self.assertEqual(client.request["tool"], "mol1")
            self.assertEqual(record["compute_job_id"], "job-test")


if __name__ == "__main__":
    unittest.main()
