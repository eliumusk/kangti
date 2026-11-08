"""One GPU worker; generic process tasks and resident predictors share the queue."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import threading
import time

from kernel.process import run_process
from kernel.utils import now

from kernel.pool import ComputeClient
from .resident import ResidentProcess


def gpu_info(index):
    result = subprocess.run(
        ["nvidia-smi", f"--id={index}", "--query-gpu=uuid,utilization.gpu,memory.used,memory.total",
         "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    uuid, utilization, used, total = [value.strip() for value in result.stdout.strip().split(",")]
    return {"gpu_uuid": uuid, "utilization_gpu": int(utilization),
            "free_mb": int(total) - int(used), "memory_used_mb": int(used)}


class GpuWorker:
    def __init__(self, client, host, gpu_index, capabilities=(), gpu_uuid=None,
                 resident_model=None, share_group=None):
        self.client = client
        self.host = host
        self.gpu_index = int(gpu_index)
        self.query_gpu = 0 if gpu_uuid else self.gpu_index
        self.info = gpu_info(self.query_gpu)
        if gpu_uuid and self.info["gpu_uuid"] != gpu_uuid:
            raise RuntimeError("visible GPU UUID does not match the assigned host GPU")
        self.worker_id = f"worker-{socket.gethostname()}-{self.gpu_index}-{os.getpid()}"
        self.capabilities = [*capabilities] if resident_model else ["process", *capabilities]
        self.share_group = share_group
        self.active_lock = threading.Lock()
        self.active = None
        self.stop = threading.Event()
        self.heartbeat_stop = threading.Event()
        self.heartbeat_thread = threading.Thread(target=self._heartbeat, daemon=True)
        self.resident_model = resident_model
        self.predictor = None
        self.model_initialization_seconds = None
        if resident_model:
            self._load_resident()
            self.capabilities.append(f"{resident_model}-resident")

    def register(self):
        return self.client.register({
            "worker_id": self.worker_id, "host": self.host, "gpu_index": self.gpu_index,
            "gpu_uuid": self.info["gpu_uuid"], "capabilities": self.capabilities,
            "share_group": self.share_group, **self.info,
        })

    def _load_resident(self):
        if self.predictor is not None:
            self.predictor.close()
        started = time.monotonic()
        self.predictor = ResidentProcess(self.resident_model, self.info["gpu_uuid"])
        self.model_initialization_seconds = round(time.monotonic() - started, 3)

    def _heartbeat(self):
        while not self.heartbeat_stop.is_set():
            try:
                self.info = gpu_info(self.query_gpu)
                with self.active_lock:
                    active = self.active
                reply = self.client.heartbeat(self.worker_id, self.info)
                if active and reply.get("cancel") and reply.get("job_id") == active["job"]["id"]:
                    active["cancel"].set()
            except Exception:
                if self.stop.is_set():
                    return
            self.heartbeat_stop.wait(1.0)

    def _monitor(self, job_id):
        path = Path(self.active["job"]["request"]["log_dir"]).parent / "gpu-samples.jsonl"
        with self.active_lock:
            active = self.active
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as stream:
            while active and not active["monitor_stop"].wait(1.0):
                try:
                    cancel_file = (active["job"]["request"].get("environment") or {}).get("KANGTI_JOB_CANCEL_FILE")
                    if cancel_file and Path(cancel_file).exists():
                        active["cancel"].set()
                    row = {"at": now(), "job_id": job_id, **gpu_info(self.query_gpu)}
                    stream.write(json.dumps(row) + "\n")
                    stream.flush()
                except (OSError, RuntimeError, subprocess.SubprocessError):
                    return

    def execute(self, job):
        request = job["request"]
        cancel = threading.Event()
        active = {"job": job, "cancel": cancel, "monitor_stop": threading.Event()}
        with self.active_lock:
            self.active = active
        monitor = threading.Thread(target=self._monitor, args=(job["id"],), daemon=True)
        monitor.start()
        try:
            if request.get("kind") == "resident":
                return self._execute_resident(request, cancel)
            environment = dict(request.get("environment") or {})
            environment["CUDA_VISIBLE_DEVICES"] = self.info["gpu_uuid"]
            process = run_process(request["argv"], request["cwd"], request["log_dir"],
                                  request.get("timeout_seconds"), env=environment, cancel=cancel)
            status = process["status"] if process["status"] in ("completed", "cancelled", "timeout") else "failed"
            return {"process": process, "host": self.host, "gpu_index": self.gpu_index,
                    "gpu_uuid": self.info["gpu_uuid"], "compute_worker_id": self.worker_id, "leased_at": process["started_at"],
                    "status": status}
        except Exception as exc:
            return {"status": "failed", "error": f"{type(exc).__name__}: {exc}",
                    "host": self.host, "gpu_index": self.gpu_index,
                    "gpu_uuid": self.info["gpu_uuid"], "compute_worker_id": self.worker_id, "leased_at": now()}
        finally:
            active["monitor_stop"].set()
            monitor.join()
            with self.active_lock:
                self.active = None

    def _execute_resident(self, request, cancel):
        if self.predictor is None or not self.predictor.ready:
            raise RuntimeError("resident model process is not ready")
        from kernel.utils import write_json
        started = time.monotonic()
        process = {"argv": [f"resident:{self.resident_model}"], "cwd": request["cwd"],
                   "started_at": now(), "status": "running"}
        try:
            outcome = self.predictor.predict(
                request["payload"], timeout=request.get("timeout_seconds"), cancel=cancel)
        except Exception as exc:
            import traceback
            outcome = {"status": "failed", "error": f"{type(exc).__name__}: {exc}",
                       "traceback": traceback.format_exc()}
        process.update(outcome, finished_at=now(),
                       elapsed_seconds=round(time.monotonic() - started, 3),
                       returncode=0 if outcome["status"] == "completed" else 1)
        Path(request["log_dir"]).mkdir(parents=True, exist_ok=True)
        write_json(Path(request["log_dir"]) / "process.json", process)
        return {"process": process, "host": self.host, "gpu_index": self.gpu_index,
                "gpu_uuid": self.info["gpu_uuid"], "compute_worker_id": self.worker_id, "leased_at": process["started_at"],
                "status": process["status"], "resident_model": self.resident_model,
                "model_initialization_seconds": self.model_initialization_seconds}

    def _complete(self, job, result):
        for attempt in range(3):
            try:
                return self.client.complete(self.worker_id, job["id"], job["lease_id"], result)
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(0.5 * (attempt + 1))

    def run(self):
        registered = False
        heartbeat_started = False
        try:
            self.register()
            registered = True
            self.heartbeat_thread.start()
            heartbeat_started = True
            failures = 0
            while not self.stop.is_set():
                if self.resident_model and not self.predictor.ready:
                    self._load_resident()
                try:
                    job = self.client.lease(self.worker_id, wait=2)
                    failures = 0
                except Exception as exc:
                    failures += 1
                    if failures == 1 or failures % 10 == 0:
                        print(f"controller unavailable; retrying: {type(exc).__name__}", flush=True)
                    if self.stop.wait(1.0):
                        break
                    try:
                        self.register()
                        failures = 0
                    except Exception:
                        pass
                    continue
                if job is None:
                    continue
                result = self.execute(job)
                self._complete(job, result)
        finally:
            with self.active_lock:
                if self.active:
                    self.active["cancel"].set()
            self.heartbeat_stop.set()
            if heartbeat_started:
                self.heartbeat_thread.join()
            if registered:
                try:
                    self.client.deregister(self.worker_id)
                except Exception:
                    pass
            if self.predictor is not None:
                self.predictor.close()

    def shutdown(self, *_):
        self.stop.set()
        with self.active_lock:
            if self.active:
                self.active["cancel"].set()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoint", default=os.environ.get("KANGTI_COMPUTE_ENDPOINT"))
    parser.add_argument("--token-file", default=os.environ.get("KANGTI_COMPUTE_TOKEN_FILE"))
    parser.add_argument("--host", default=os.environ.get("KANGTI_HOST") or socket.gethostname())
    parser.add_argument("--gpu", type=int, required=True)
    parser.add_argument("--gpu-uuid")
    parser.add_argument("--capability", action="append", default=[])
    parser.add_argument("--resident", choices=("esmfold2", "mol1", "chai"))
    parser.add_argument("--share-group")
    args = parser.parse_args(argv)
    client = ComputeClient(args.endpoint, Path(args.token_file).read_text().strip())
    worker = GpuWorker(client, args.host, args.gpu, args.capability,
                       gpu_uuid=args.gpu_uuid, resident_model=args.resident,
                       share_group=args.share_group)
    signal.signal(signal.SIGTERM, worker.shutdown)
    signal.signal(signal.SIGINT, worker.shutdown)
    worker.run()


if __name__ == "__main__":
    main()
