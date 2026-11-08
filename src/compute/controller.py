"""Thread-safe durable tool queue with authenticated worker leases."""
from __future__ import annotations

from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading
import time
import uuid

from kernel.utils import now, read_json, write_json

TERMINAL = {"completed", "failed", "cancelled", "timeout", "lost"}


class ComputeError(ValueError):
    pass


class Controller:
    def __init__(self, event_path=None):
        self.condition = threading.Condition()
        self.jobs = {}
        self.workers = {}
        self.event_path = Path(event_path) if event_path else None
        self.state_path = self.event_path.with_suffix(".state.json") if self.event_path else None
        if self.state_path and self.state_path.exists():
            state = read_json(self.state_path)
            if state.get("schema_version") != 1:
                raise ComputeError("Unsupported compute state schema")
            self.jobs, self.workers = state["jobs"], state["workers"]
            # Persist active lease identities. A restarted controller gives workers
            # a bounded reconnect grace period instead of scheduling duplicate jobs.
            for worker in self.workers.values():
                worker["last_seen"] = time.monotonic()

    def _persist(self):
        if self.state_path:
            self.state_path.parent.mkdir(parents=True, exist_ok=True)
            write_json(self.state_path, {"schema_version": 1, "jobs": self.jobs, "workers": self.workers})
            with self.state_path.open("rb") as stream:
                os.fsync(stream.fileno())

    def _event(self, kind, **data):
        if self.event_path:
            self.event_path.parent.mkdir(parents=True, exist_ok=True)
            with self.event_path.open("a", encoding="utf-8") as stream:
                import json
                stream.write(json.dumps({"at": now(), "type": kind, **data}) + "\n")
            self._persist()

    def submit(self, request):
        job_id = request.get("id") or f"job-{uuid.uuid4().hex[:16]}"
        if not isinstance(job_id, str) or not job_id.startswith("job-"):
            raise ComputeError("job id must start with job-")
        with self.condition:
            self._reap_locked()
            if job_id in self.jobs:
                if self.jobs[job_id]["request"] != request:
                    raise ComputeError("same job id has a different request")
                return self.jobs[job_id]
            job = {"id": job_id, "request": request, "status": "queued",
                   "submitted_at": now(), "worker_id": None, "lease_id": None,
                   "started_at": None, "finished_at": None, "result": None,
                   "cancel_requested": False}
            self.jobs[job_id] = job
            self._event("queued", job_id=job_id, tool=request.get("tool"))
            self.condition.notify_all()
            return job

    def register(self, registration):
        required = {"worker_id", "host", "gpu_index", "gpu_uuid", "capabilities"}
        if not required <= set(registration):
            raise ComputeError(f"worker registration needs {sorted(required)}")
        worker_id = registration["worker_id"]
        with self.condition:
            self._reap_locked()
            for other in self.workers.values():
                if ((other["host"], other["gpu_uuid"]) == (registration["host"], registration["gpu_uuid"])
                        and other["worker_id"] != worker_id and other["state"] != "offline"):
                    group = registration.get("share_group")
                    if not group or group != other.get("share_group"):
                        raise ComputeError("GPU is already owned by another live worker")
            worker = self.workers.get(worker_id)
            if worker and worker["job_id"]:
                raise ComputeError("busy worker cannot re-register; retire the lost worker first")
            self.workers[worker_id] = {**registration, "state": "idle", "job_id": None,
                                       "lease_id": None, "last_seen": time.monotonic()}
            self._event("worker_ready", worker_id=worker_id,
                        host=registration["host"], gpu=registration["gpu_index"])
            self.condition.notify_all()
            return self.workers[worker_id]

    def deregister(self, worker_id):
        with self.condition:
            self._reap_locked()
            worker = self.workers.get(worker_id)
            if not worker:
                raise ComputeError("unknown worker")
            if worker["job_id"]:
                job = self.jobs[worker["job_id"]]
                if job["status"] not in TERMINAL:
                    raise ComputeError("cannot deregister a busy worker")
            worker.update(state="offline", job_id=None, lease_id=None)
            self._event("worker_offline", worker_id=worker_id, reason="deregistered")
            self.condition.notify_all()
            return worker

    def lease(self, worker_id, wait=0):
        deadline = time.monotonic() + wait
        with self.condition:
            self._reap_locked()
            worker = self.workers.get(worker_id)
            if not worker:
                raise ComputeError("unknown worker")
            if worker["state"] == "offline":
                raise ComputeError("offline worker must register before leasing")
            if worker["job_id"]:
                raise ComputeError("busy worker cannot lease another job")
            while True:
                self._reap_locked()
                worker["last_seen"] = time.monotonic()
                reserved_mb = self._reserved_memory_locked(worker)
                for job in self.jobs.values():
                    if job["status"] != "queued":
                        continue
                    request = job["request"]
                    if not set(request.get("requires") or ()) <= set(worker["capabilities"]):
                        continue
                    minimum_free_mb = request.get("minimum_free_mb", 0)
                    if worker.get("free_mb", 0) < minimum_free_mb + reserved_mb:
                        continue
                    lease_id = uuid.uuid4().hex
                    job.update(status="running", worker_id=worker_id, lease_id=lease_id,
                               started_at=now(), host=worker["host"], gpu_uuid=worker["gpu_uuid"],
                               reserved_mb=minimum_free_mb)
                    worker.update(state="busy", job_id=job["id"], lease_id=lease_id)
                    self._event("started", job_id=job["id"], worker_id=worker_id)
                    return job
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return None
                self.condition.wait(min(remaining, 1.0))

    def _reserved_memory_locked(self, worker):
        return sum(job.get("reserved_mb", 0) for job in self.jobs.values()
                   if job["status"] == "running"
                   and (job.get("host"), job.get("gpu_uuid")) == (worker["host"], worker["gpu_uuid"]))

    def heartbeat(self, worker_id, metrics=None):
        with self.condition:
            self._reap_locked()
            worker = self.workers.get(worker_id)
            if not worker:
                raise ComputeError("unknown worker")
            if worker["state"] == "offline" and not worker["job_id"]:
                raise ComputeError("offline worker must register before heartbeat")
            worker["last_seen"] = time.monotonic()
            if metrics:
                worker.update(metrics)
            if worker["job_id"]:
                job = self.jobs[worker["job_id"]]
                return {"job_id": job["id"], "cancel": job["cancel_requested"]}
            return {"job_id": None, "cancel": False}

    def complete(self, worker_id, job_id, lease_id, result):
        with self.condition:
            self._reap_locked()
            job = self.jobs.get(job_id)
            if not job or job["worker_id"] != worker_id or job["lease_id"] != lease_id:
                raise ComputeError("completion does not own the active job lease")
            status = result.get("status")
            if status not in TERMINAL - {"lost"}:
                raise ComputeError("invalid worker result status")
            if job["status"] != "running":
                if job["result"] == result:
                    return job
                raise ComputeError("job is no longer running")
            job.update(status=status, result=result, finished_at=now())
            worker = self.workers[worker_id]
            worker.update(state="idle", job_id=None, lease_id=None)
            self._event("finished", job_id=job_id, worker_id=worker_id, status=status)
            self.condition.notify_all()
            return job

    def cancel(self, job_id):
        with self.condition:
            self._reap_locked()
            job = self.jobs[job_id]
            if job["status"] in TERMINAL:
                return job
            job["cancel_requested"] = True
            if job["status"] == "queued":
                job.update(status="cancelled", finished_at=now())
                self.condition.notify_all()
            self._event("cancel_requested", job_id=job_id)
            return job

    def job(self, job_id, wait=0):
        deadline = time.monotonic() + wait
        with self.condition:
            while True:
                self._reap_locked()
                job = self.jobs.get(job_id)
                if not job:
                    raise ComputeError("unknown job")
                if job["status"] in TERMINAL:
                    return job
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return job
                self.condition.wait(min(remaining, 1.0))

    def status(self):
        with self.condition:
            self._reap_locked()
            return {"jobs": dict(Counter(job["status"] for job in self.jobs.values())),
                    "workers": [{key: value for key, value in worker.items()
                                 if key not in ("lease_id",)} for worker in self.workers.values()]}

    def _reap_locked(self):
        # The submitting subprocess can be killed before its HTTP cancellation
        # arrives. Workers monitor this marker only after leasing; the controller
        # must also observe it for queued work, including after a restart.
        for job in self.jobs.values():
            if job['status'] != 'queued':
                continue
            marker = (job['request'].get('environment') or {}).get('KANGTI_JOB_CANCEL_FILE')
            if marker and Path(marker).is_file():
                job.update(status='cancelled', cancel_requested=True, finished_at=now(),
                           result={'status': 'cancelled', 'reason': 'owner_cancellation_marker'})
                self._event('cancel_requested', job_id=job['id'], reason='owner_cancellation_marker')
                self.condition.notify_all()
        timestamp = time.monotonic()
        for worker in self.workers.values():
            if worker["state"] == "offline" or timestamp - worker["last_seen"] < 45:
                continue
            worker["state"] = "offline"
            if worker["job_id"]:
                job = self.jobs[worker["job_id"]]
                job.update(status="lost", cancel_requested=True, finished_at=now(),
                           result={"status": "lost", "error": "worker heartbeat expired"})
                self._event("lost", job_id=job["id"], worker_id=worker["worker_id"])
            self._event("worker_offline", worker_id=worker["worker_id"])
            self.condition.notify_all()


def serve(controller, address, token):
    class Handler(BaseHTTPRequestHandler):
        def _body(self):
            try:
                size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                raise ComputeError("invalid content length") from None
            if not 0 < size <= 2_000_000:
                raise ComputeError("JSON body must be 1..2000000 bytes")
            value = json.loads(self.rfile.read(size))
            if not isinstance(value, dict):
                raise ComputeError("JSON body must be an object")
            return value

        def _send(self, value, status=200):
            data = json.dumps(value).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/v1/health":
                self._send({"status": "ok"})
                return
            if self.path == "/v1/status" and self.headers.get("X-Kangti-Token") == token:
                self._send(controller.status())
                return
            self._send({"error": "not found"}, 404)

        def do_POST(self):
            try:
                if self.headers.get("X-Kangti-Token") != token:
                    self._send({"error": "unauthorized"}, 403)
                    return
                body = self._body()
                routes = {
                    "/v1/jobs": lambda: controller.submit(body["job"]),
                    "/v1/jobs/get": lambda: controller.job(body["id"], min(20, body.get("wait", 0))),
                    "/v1/jobs/cancel": lambda: controller.cancel(body["id"]),
                    "/v1/workers/register": lambda: controller.register(body["worker"]),
                    "/v1/workers/deregister": lambda: controller.deregister(body["worker_id"]),
                    "/v1/workers/lease": lambda: controller.lease(body["worker_id"], min(20, body.get("wait", 0))),
                    "/v1/workers/heartbeat": lambda: controller.heartbeat(body["worker_id"], body.get("metrics")),
                    "/v1/workers/complete": lambda: controller.complete(
                        body["worker_id"], body["job_id"], body["lease_id"], body["result"]),
                }
                if self.path not in routes:
                    self._send({"error": "not found"}, 404)
                    return
                self._send({"value": routes[self.path]()})
            except (ComputeError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
                self._send({"error": f"{type(exc).__name__}: {exc}"}, 400)

        def log_message(self, *args):
            pass

    class ComputeHttpServer(ThreadingHTTPServer):
        request_queue_size = 256
        daemon_threads = True

    return ComputeHttpServer(address, Handler)


def main(argv=None):
    import argparse
    import secrets
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args(argv)
    args.workspace.mkdir(parents=True, exist_ok=True)
    import fcntl
    lock = (args.workspace / "controller.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    token_path = args.workspace / "token"
    token = token_path.read_text().strip() if token_path.is_file() else secrets.token_urlsafe(32)
    if not token_path.exists():
        token_path.write_text(token + "\n", encoding="utf-8")
    token_path.chmod(0o600)
    controller = Controller(args.workspace / "events.jsonl")
    server = serve(controller, (args.host, args.port), token)
    write_json(args.workspace / "controller.json",
               {"endpoint": f"http://{args.host}:{args.port}", "pid": __import__("os").getpid()})
    try:
        server.serve_forever()
    finally:
        write_json(args.workspace / "status.json", controller.status())
        server.server_close()
        lock.close()


if __name__ == "__main__":
    main()
