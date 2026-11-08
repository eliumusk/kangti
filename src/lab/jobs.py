"""Durable operation jobs with idempotent submission and detached execution."""
from __future__ import annotations

import argparse
from dataclasses import replace
import fcntl
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import threading
import time

from kernel.config import ROOT
from kernel.utils import digest, now
from .domain import Job, TERMINAL_STATES
from .lab import Lab, new_id
from .registry import normalize, OPERATIONS


def identity(pid):
    try:
        text = Path(f"/proc/{pid}/stat").read_text()
        fields = text[text.rindex(")") + 2:].split()
        if fields[0] == "Z":
            return None
        return fields[19]
    except (OSError, ValueError, IndexError):
        return None


class Jobs:
    def __init__(self, lab):
        self.lab = lab
        self.directory = lab.workspace.root / "jobs"
        self.directory.mkdir(exist_ok=True)

    def update(self, job_id, **changes):
        def update(state):
            old = state[job_id]
            if old.execution in TERMINAL_STATES:
                return [], old
            new = replace(old, **changes, revision=old.revision + 1)
            return [new], new
        return self.lab.store.transaction(update)

    def submit(self, request, *, key=None, new_attempt=False, launch=True, _with_reuse=False):
        request = normalize(request)
        fingerprint = digest({"request": request, "contract": self.lab.campaign.contract_sha256})
        key = key or fingerprint
        if new_attempt:
            key = f"{key}:{new_id('attempt')}"
        def create(state):
            existing = next((x for x in state.values() if isinstance(x, Job) and x.idempotency_key == key), None)
            if existing:
                if existing.request_sha256 != fingerprint:
                    raise ValueError("Idempotency key already refers to a different request")
                return [], (existing, True)
            job = Job(id=new_id("job"), created_at=now(), request=request,
                      request_sha256=fingerprint, idempotency_key=key)
            return [job], (job, False)
        job, reused = self.lab.store.transaction(create)
        if launch and job.execution == "queued":
            self.start(job.id)
        job = self.get(job.id)
        return (job, reused) if _with_reuse else job

    def submit_response(self, request, **options):
        job, reused = self.submit(request, _with_reuse=True, **options)
        result = job.to_dict() | {'job_reused': reused}
        if reused:
            result['messages'] = [f'[JOB REUSED] Existing job {job.id} returned; no new task was launched.']
            if job.execution == 'succeeded' and job.request['operation'] == 'evaluate.v4':
                from .transparency import evaluation_response
                ids = job.result.get('evaluation_ids', [])
                result['result'] = evaluation_response(self.lab, ids, ids, job.id, job.request.get('experiment'))
        return result

    def start(self, job_id):
        directory = self.directory / job_id
        directory.mkdir(exist_ok=True)
        # The runner takes a per-job flock before doing anything. Duplicate launch
        # attempts cannot cause duplicate scientific calls.
        with (directory / "runner.log").open("a") as log:
            process = subprocess.Popen([sys.executable, "-m", "lab.jobs", "--root", str(self.lab.workspace.root),
                                        "--run", job_id], cwd=ROOT,
                                       env=os.environ | {"PYTHONPATH": str(ROOT / "src")},
                                       stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                       start_new_session=True)
        threading.Thread(target=process.wait, daemon=True).start()
        return process.pid

    def get(self, job_id):
        job = self.lab.get(job_id, Job)
        return self._reconcile(job)

    def _reconcile(self, job):
        if job.execution == "running" and job.host == socket.gethostname():
            if identity(job.pid) != job.process_identity:
                # Descendant processes and remote workers observe the same
                # cancellation file even when their Lab supervisor was killed.
                directory = self.directory / job.id
                directory.mkdir(exist_ok=True)
                (directory / "cancel").touch()
                objects = [item.id for item in self.lab.list() if getattr(item, "job_id", None) == job.id]
                partial = job.result | ({"partial_object_ids": objects} if objects else {})
                job = self.update(job.id, execution="interrupted", phase="worker_lost", finished_at=now(),
                                  production="partial" if partial else "not_applicable", result=partial,
                                  error={"kind": "worker_lost", "stage": job.phase, "retryable": True,
                                         "message": "Worker exited without a terminal result; partial artifacts are retained"})
        return job

    def list(self):
        # A single journal replay is sufficient for all terminal/live records.
        # Replaying once per old Job makes warm startup quadratic in history size.
        return [self._reconcile(item) for item in self.lab.list("job")]

    def recover(self):
        recovered = []
        for job in self.list():
            if job.execution == "queued":
                self.start(job.id)
            recovered.append(job)
        return recovered

    def wait(self, job_id, timeout=30):
        if not 0 <= timeout <= 60:
            raise ValueError("wait timeout must be between 0 and 60 seconds")
        deadline = time.monotonic() + timeout
        while True:
            job = self.get(job_id)
            if job.execution in TERMINAL_STATES or time.monotonic() >= deadline:
                return job
            time.sleep(min(.2, max(0., deadline - time.monotonic())))

    def wait_many(self, ids, *, mode="any", timeout=30, cursor=None):
        if not isinstance(ids, list) or not ids or any(not isinstance(i, str) for i in ids):
            raise ValueError("ids must be a nonempty list of job IDs")
        if mode not in {"any", "all"} or not 0 <= timeout <= 60:
            raise ValueError("mode must be any/all and timeout must be in 0..60")
        ids = list(dict.fromkeys(ids))
        cursor = {} if cursor is None else cursor
        if not isinstance(cursor, dict) or set(cursor) - set(ids) or any(type(v) is not int or v < 0 for v in cursor.values()):
            raise ValueError("cursor must map selected IDs to nonnegative revisions")
        deadline = time.monotonic() + timeout
        while True:
            state = self.lab.store.read()
            if any(not isinstance(state.get(i), Job) for i in ids):
                raise ValueError("Unknown Job in wait selection")
            selected = [self._reconcile(state[i]) for i in ids]
            changed = [j for j in selected if j.revision > cursor.get(j.id, -1)]
            pending = [j.id for j in selected if j.execution not in TERMINAL_STATES]
            ready = not pending if mode == "all" else any(j.execution in TERMINAL_STATES for j in changed)
            if ready or time.monotonic() >= deadline:
                return {"jobs": [j.to_dict() for j in changed],
                        "cursor": {j.id: j.revision for j in selected}, "pending": pending,
                        "condition_met": ready, "all_finished": not pending}
            time.sleep(min(.5, max(0., deadline-time.monotonic())))

    def cancel(self, job_id):
        job = self.get(job_id)
        if job.execution in TERMINAL_STATES:
            return job
        directory = self.directory / job.id
        directory.mkdir(exist_ok=True)
        (directory / "cancel").touch()
        if job.execution == "queued":
            return self.update(job.id, execution="cancelled", phase="cancelled", cancellation_requested=True,
                               finished_at=now())
        self.update(job.id, cancellation_requested=True)
        # Cancellation is cooperative first: nested GPU/process calls see the
        # file-backed event and release leases before their supervisor returns.
        return self.wait(job.id, timeout=5)


def execute(root, job_id):
    lab = Lab.open(root)
    jobs = Jobs(lab)
    directory = jobs.directory / job_id
    directory.mkdir(exist_ok=True)
    with (directory / "execution.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        job = jobs.get(job_id)
        if job.execution != "queued":
            return
        cancel_file = directory / "cancel"
        os.environ["KANGTI_JOB_CANCEL_FILE"] = str(cancel_file)
        os.environ["KANGTI_JOB_ID"] = job_id
        os.environ["KANGTI_JOB_PROGRESS_FILE"] = str(directory / "progress.json")
        jobs.update(job_id, execution="running", phase="starting", pid=os.getpid(),
                    process_identity=identity(os.getpid()), host=socket.gethostname(),
                    started_at=now(), heartbeat_at=now())
        stopped = threading.Event()
        expired = threading.Event()
        timeout = OPERATIONS[job.request["operation"]].timeout
        def watch():
            deadline = time.monotonic() + timeout
            while not stopped.wait(2):
                if time.monotonic() >= deadline:
                    expired.set()
                    cancel_file.touch()
                changes = {"heartbeat_at": now()}
                progress_path = directory / "progress.json"
                if progress_path.exists():
                    from kernel.utils import read_json
                    changes["phase"] = read_json(progress_path)["phase"]
                jobs.update(job_id, **changes)
        def cancelled(signum, frame):
            cancel_file.touch()
        signal.signal(signal.SIGTERM, cancelled)
        signal.signal(signal.SIGINT, cancelled)
        thread = threading.Thread(target=watch, daemon=True)
        thread.start()
        def progress(phase, result=None):
            if cancel_file.exists():
                raise InterruptedError("Job cancellation requested")
            changes = {"phase": phase, "heartbeat_at": now()}
            from kernel.utils import write_json
            write_json(directory / "progress.json", {"phase": phase})
            if result is not None:
                changes.update(result=result, production="partial")
            jobs.update(job_id, **changes)
        try:
            from .operations import Operations
            result = Operations(lab, progress).run(job.request, job_id)
            terminal = "timed_out" if expired.is_set() else "cancelled" if cancel_file.exists() else "succeeded"
            jobs.update(job_id, execution=terminal, phase=terminal, finished_at=now(),
                        production=result["production"], result=result["data"])
        except Exception as exc:
            terminal = "timed_out" if expired.is_set() else "cancelled" if cancel_file.exists() else "failed"
            current = jobs.get(job_id)
            object_ids = [item.id for item in lab.list() if getattr(item, "job_id", None) == job_id]
            partial = current.result | ({"partial_object_ids": object_ids} if object_ids else {})
            kind = "timeout" if expired.is_set() else "cancelled" if cancel_file.exists() else (
                "invalid_input" if isinstance(exc, ValueError) else getattr(exc, "kind", "tool_error"))
            error = {"kind": kind, "stage": getattr(exc, "stage", current.phase),
                     "retryable": True if kind in {"timeout", "cancelled"} else
                                  getattr(exc, "retryable", kind == "tool_error"),
                     "message": str(exc), "details": getattr(exc, "details", {}),
                     "partial_artifact_directory": str(directory.relative_to(lab.workspace.root)),
                     "partial_object_ids": object_ids}
            jobs.update(job_id, execution=terminal, phase=terminal, error=error, finished_at=now(),
                        production="partial" if partial else "not_applicable", result=partial)
        finally:
            stopped.set()
            thread.join(timeout=3)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True)
    p.add_argument("--run", required=True)
    args = p.parse_args()
    execute(args.root, args.run)


if __name__ == "__main__":
    main()
