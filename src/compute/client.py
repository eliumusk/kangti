"""Authenticated JSON client used by tool processes and remote GPU workers."""
from __future__ import annotations

import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request
import uuid


class ComputeClient:
    def __init__(self, endpoint, token):
        self.endpoint = endpoint.rstrip("/")
        self.token = token

    @classmethod
    def from_env(cls):
        endpoint = os.environ.get("KANGTI_COMPUTE_ENDPOINT")
        token_file = os.environ.get("KANGTI_POOL_FILE") or os.environ.get("KANGTI_COMPUTE_TOKEN_FILE")
        if not endpoint and not token_file:
            return None
        if not endpoint or not token_file:
            raise ValueError("compute endpoint and token file must be configured together")
        return cls(endpoint, Path(token_file).read_text(encoding="utf-8").strip())

    def call(self, path, value, timeout=30):
        request = urllib.request.Request(
            self.endpoint + path, data=json.dumps(value).encode(),
            headers={"Content-Type": "application/json", "X-Kangti-Token": self.token},
            method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.load(response)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")
            raise RuntimeError(f"compute {path}: HTTP {exc.code}: {detail}") from None
        if "value" not in payload:
            raise RuntimeError(f"compute {path} returned no value")
        return payload["value"]

    def status(self):
        request = urllib.request.Request(self.endpoint + "/v1/status",
                                         headers={"X-Kangti-Token": self.token})
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.load(response)

    def submit(self, request):
        request = dict(request)
        request.setdefault("id", f"job-{uuid.uuid4().hex[:16]}")
        return self.call("/v1/jobs", {"job": request})

    def wait(self, job_id, timeout=None, cancel=None):
        deadline = None if timeout is None else time.monotonic() + timeout
        cancelling = False
        disconnected_since = None
        while True:
            remaining = None if deadline is None else deadline - time.monotonic()
            wait = 5 if remaining is None else min(5, max(0, remaining))
            try:
                job = self.call("/v1/jobs/get", {"id": job_id, "wait": wait}, timeout=30)
                disconnected_since = None
            except (urllib.error.URLError, OSError):
                disconnected_since = disconnected_since or time.monotonic()
                if time.monotonic() - disconnected_since > 30:
                    raise
                time.sleep(.2)
                continue
            if job["status"] not in ("queued", "running"):
                return job
            if os.environ.get("KANGTI_JOB_PROGRESS_FILE"):
                from utils import write_json
                write_json(os.environ["KANGTI_JOB_PROGRESS_FILE"], {
                    "phase": "waiting:compute_pool" if job["status"] == "queued" else "executing:compute_pool",
                    "compute_job_id": job_id})
            if (cancel and cancel.is_set()) or (remaining is not None and remaining <= 0):
                if not cancelling:
                    self.call("/v1/jobs/cancel", {"id": job_id})
                    cancelling = True
                    deadline = time.monotonic() + 20
                elif remaining <= 0:
                    raise TimeoutError(f"compute worker did not stop job {job_id}")
            time.sleep(0.1)

    def run(self, request, timeout=None, cancel=None):
        job = self.submit(request)
        return self.wait(job["id"], timeout=timeout, cancel=cancel)

    def register(self, worker):
        return self.call("/v1/workers/register", {"worker": worker})

    def lease(self, worker_id, wait=5):
        return self.call("/v1/workers/lease", {"worker_id": worker_id, "wait": wait}, timeout=30)

    def deregister(self, worker_id):
        return self.call("/v1/workers/deregister", {"worker_id": worker_id}, timeout=5)

    def heartbeat(self, worker_id, metrics=None):
        return self.call("/v1/workers/heartbeat", {"worker_id": worker_id, "metrics": metrics or {}})

    def complete(self, worker_id, job_id, lease_id, result):
        return self.call("/v1/workers/complete", {"worker_id": worker_id, "job_id": job_id,
                                                  "lease_id": lease_id, "result": result})
