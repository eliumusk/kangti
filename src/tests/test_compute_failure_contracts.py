"""Regression contracts for compute-pool failure handling.

These tests constrain externally visible safety behavior, not the scheduling algorithm.
"""
from pathlib import Path
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import URLError

from compute.controller import ComputeError, Controller
from compute.resident import ResidentProcess
from compute.worker import GpuWorker
from scripts.gpu_pool_fleet import cuda_probe


def _blocking_resident(model, gpu_uuid):
    def predict(payload):
        Path(f"{payload['result']}.started").write_text("started", encoding="utf-8")
        if payload.get("block", True):
            time.sleep(30)
        else:
            Path(payload["result"]).write_text("completed", encoding="utf-8")
    return predict


class ControllerFailureContracts(unittest.TestCase):
    def setUp(self):
        self.controller = Controller()

    @staticmethod
    def registration(worker_id="worker-a", **updates):
        value = {
            "worker_id": worker_id,
            "host": "node-a",
            "gpu_index": 0,
            "gpu_uuid": "GPU-a",
            "capabilities": ["process"],
        }
        value.update(updates)
        return value

    def lease_one_job(self):
        self.controller.register(self.registration())
        self.controller.submit({"id": "job-a"})
        leased = self.controller.lease("worker-a")
        self.controller.workers["worker-a"]["last_seen"] -= 50
        return leased

    def test_expired_busy_job_is_lost_without_a_status_request(self):
        self.lease_one_job()
        self.assertEqual(self.controller.job("job-a")["status"], "lost")

    def test_offline_worker_must_register_before_leasing(self):
        self.controller.register(self.registration())
        self.controller.workers["worker-a"]["last_seen"] -= 50
        self.controller.status()
        self.controller.submit({"id": "job-a"})
        with self.assertRaises(ComputeError):
            self.controller.lease("worker-a")
        self.controller.register(self.registration())
        self.assertEqual(self.controller.lease("worker-a")["id"], "job-a")

    def test_lost_worker_can_be_explicitly_retired_and_replaced(self):
        self.lease_one_job()
        self.controller.status()
        self.controller.deregister("worker-a")
        self.controller.register(self.registration())
        self.assertEqual(self.controller.workers["worker-a"]["state"], "idle")
        self.assertIsNone(self.controller.workers["worker-a"]["job_id"])

    def test_packed_workers_cannot_spend_one_memory_snapshot_twice(self):
        for worker_id in ("worker-a", "worker-b"):
            self.controller.register(self.registration(
                worker_id,
                capabilities=["example-resident"],
                share_group="example-packed",
                free_mb=8000,
                memory_used_mb=0,
            ))
        for job_id in ("job-a", "job-b"):
            self.controller.submit({
                "id": job_id,
                "requires": ["example-resident"],
                "minimum_free_mb": 8000,
            })
        leased = self.controller.lease("worker-a")
        self.assertIsNotNone(leased)
        self.assertIsNone(self.controller.lease("worker-b"))
        self.assertEqual(self.controller.jobs["job-b"]["status"], "queued")
        self.controller.complete("worker-a", "job-a", leased["lease_id"], {"status": "completed"})
        self.assertEqual(self.controller.lease("worker-b")["id"], "job-b")


class WorkerFailureContracts(unittest.TestCase):
    info = {
        "gpu_uuid": "GPU-test",
        "utilization_gpu": 0,
        "free_mb": 24000,
        "memory_used_mb": 0,
    }

    def test_completion_retries_one_transient_transport_failure(self):
        class FlakyClient:
            def __init__(self):
                self.completions = 0
                self.job = {
                    "id": "job-a",
                    "lease_id": "lease-a",
                    "request": {},
                }

            def register(self, worker):
                return worker

            def heartbeat(self, worker_id, metrics=None):
                return {"job_id": None, "cancel": False}

            def lease(self, worker_id, wait=0):
                return self.job

            def complete(self, worker_id, job_id, lease_id, result):
                self.completions += 1
                if self.completions == 1:
                    raise URLError("temporary transport failure")
                return {"id": job_id, "status": "completed"}

            def deregister(self, worker_id):
                return None

        client = FlakyClient()
        with patch("compute.worker.gpu_info", return_value=self.info):
            worker = GpuWorker(client, "test-host", 0)

        def execute(job):
            worker.stop.set()
            return {"status": "completed"}

        with patch.object(worker, "execute", side_effect=execute):
            worker.run()
        self.assertEqual(client.completions, 2)

    def assert_resident_interrupted(self, cancel):
        def process_factory(model, gpu_uuid):
            return ResidentProcess(model, gpu_uuid, builder=_blocking_resident)

        with tempfile.TemporaryDirectory() as raw, \
             patch("compute.worker.gpu_info", return_value=self.info), \
             patch("compute.worker.ResidentProcess", side_effect=process_factory):
            worker = GpuWorker(None, "test-host", 0, resident_model="mol1")
            marker = Path(raw) / "result.json.started"
            job = {
                "id": "job-resident",
                "request": {
                    "kind": "resident",
                    "timeout_seconds": 60 if cancel else 0.05,
                    "payload": {"result": str(Path(raw) / "result.json")},
                    "cwd": raw,
                    "log_dir": str(Path(raw) / "logs"),
                },
            }
            results = {}
            thread = threading.Thread(
                target=lambda: results.setdefault("result", worker.execute(job)),
                daemon=True,
            )
            thread.start()
            deadline = time.monotonic() + 2
            while not marker.exists() and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(marker.exists())
            if cancel:
                with worker.active_lock:
                    worker.active["cancel"].set()
            thread.join(2)
            try:
                self.assertFalse(thread.is_alive())
                self.assertEqual(
                    results["result"]["status"],
                    "cancelled" if cancel else "timeout",
                )
            finally:
                worker.predictor.close()
                thread.join(2)

    def test_resident_cancellation_interrupts_noncooperative_predictor(self):
        self.assert_resident_interrupted(cancel=True)

    def test_resident_timeout_interrupts_noncooperative_predictor(self):
        self.assert_resident_interrupted(cancel=False)

    def test_resident_worker_reloads_after_timeout(self):
        with tempfile.TemporaryDirectory() as raw:
            jobs = []
            for index, block in enumerate((True, False)):
                jobs.append({
                    "id": f"job-{index}",
                    "lease_id": f"lease-{index}",
                    "request": {
                        "kind": "resident",
                        "timeout_seconds": 0.05 if block else 5,
                        "payload": {"result": str(Path(raw) / f"result-{index}"), "block": block},
                        "cwd": raw,
                        "log_dir": str(Path(raw) / f"logs-{index}"),
                    },
                })
            results = []

            class Client:
                def register(self, worker):
                    return worker

                def heartbeat(self, worker_id, metrics=None):
                    return {"job_id": None, "cancel": False}

                def lease(self, worker_id, wait=0):
                    return jobs.pop(0)

                def complete(self, worker_id, job_id, lease_id, result):
                    results.append(result)
                    if len(results) == 2:
                        worker.stop.set()
                    return result

                def deregister(self, worker_id):
                    return None

            processes = []

            def process_factory(model, gpu_uuid):
                process = ResidentProcess(model, gpu_uuid, builder=_blocking_resident)
                processes.append(process)
                return process

            with patch("compute.worker.gpu_info", return_value=self.info), \
                 patch("compute.worker.ResidentProcess", side_effect=process_factory):
                worker = GpuWorker(Client(), "test-host", 0, resident_model="mol1")
                worker.run()
            self.assertEqual([result["status"] for result in results], ["timeout", "completed"])
            self.assertEqual(len(processes), 2)
            self.assertNotEqual(processes[0].process.pid, processes[1].process.pid)
            self.assertEqual((Path(raw) / "result-1").read_text(encoding="utf-8"), "completed")


class FleetHealthContracts(unittest.TestCase):
    def test_local_cuda_probe_isolates_the_requested_gpu(self):
        with patch("scripts.gpu_pool_fleet.socket.gethostname", return_value="node-a"), \
             patch("scripts.gpu_pool_fleet.subprocess.run",
                   return_value=subprocess.CompletedProcess([], 0, "", "")) as run:
            self.assertEqual(cuda_probe({"name": "node-a"}, 3), 0)
        self.assertEqual(run.call_args.kwargs["env"]["CUDA_VISIBLE_DEVICES"], "3")


if __name__ == "__main__":
    unittest.main()
