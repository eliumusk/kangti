"""One recorded compute step: output directory, GPU lease, timeout and record.

Both agent-facing entry points (`tools.py` for the built-in science commands,
`generate.py` for the frozen generators) run every call through here, so there
is exactly one place that decides what a step record contains and when a GPU is
reserved. The record is written before the work starts and again when it ends,
so a killed or crashed step still leaves evidence behind.
"""
import os
from pathlib import Path
import socket
import subprocess

from runtime import gpu_lease, run_process
from utils import now, write_json


def gpu_uuid(index):
    return subprocess.check_output(["nvidia-smi", f"--id={index}", "--query-gpu=uuid", "--format=csv,noheader"],
                                   text=True, timeout=10).strip()


def run(root, directory, argv, environment, timeout, gpus=(), minimum_free_mb=12000,
        lease_timeout=None, cancel=None, cwd=None, record_name="step.json", record=None,
        host=None, log_dir="logs", prepare=None):
    """Create `directory`, run `argv` under a GPU lease and return (record, directory).

    `environment(uuid)` builds the child environment once the leased GPU is known.
    `prepare(directory)` writes anything the command needs to read on startup.
    """
    from lab.cancellation import Cancellation
    cancel = Cancellation(cancel)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    if prepare is not None:
        prepare(directory)
    cwd = Path(cwd or directory)
    record = dict(record or {})
    record.update(argv=[str(argument) for argument in argv], cwd=str(cwd),
                  host=host or socket.gethostname(), started_at=now(), status="waiting_gpu")
    path = directory / record_name
    write_json(path, record)
    progress_file = os.environ.get("KANGTI_JOB_PROGRESS_FILE")
    if progress_file and gpus:
        write_json(progress_file, {"phase": "waiting:gpu"})
    try:
        from compute.client import ComputeClient
        client = ComputeClient.from_env()
        if client is not None and gpus:
            child_environment = {key: str(value) for key, value in environment(None).items()
                                 if not any(marker in key.upper() for marker in
                                            ("SECRET", "PASSWORD", "CREDENTIAL", "AUTH", "API_KEY", "TOKEN"))
                                 or key == "KANGTI_COMPUTE_TOKEN_FILE"}
            request = {
                "argv": [str(argument) for argument in argv], "cwd": str(cwd),
                "log_dir": str(directory / log_dir), "environment": child_environment,
                "timeout_seconds": timeout, "tool": record.get("tool"),
                "requires": (os.environ["KANGTI_COMPUTE_REQUIRE"].split(",")
                             if os.environ.get("KANGTI_COMPUTE_REQUIRE")
                             else record.get("compute_requires", ["process"])),
                "minimum_free_mb": minimum_free_mb,
            }
            if record.get("resident_model"):
                request.update(kind="resident", payload={
                    "request": str(directory / "request.json"),
                    "result": str(directory / "result.json")})
            job = client.run(request, timeout=timeout + (lease_timeout or 0), cancel=cancel)
            record.update(job.get("result") or {"status": job["status"]},
                          compute_job_id=job["id"], compute_status=job["status"],
                          compute_queued_at=job["submitted_at"])
        else:
            with gpu_lease(Path(root), list(gpus), lease_timeout, minimum_free_mb, cancel, host=record["host"]) as index:
                if progress_file:
                    write_json(progress_file, {"phase": f"executing:{record.get('tool', 'science')}"})
                if index is not None:
                    record.update(gpu_index=index, gpu_uuid=gpu_uuid(index), leased_at=now())
                    write_json(path, record)
                process = run_process([str(argument) for argument in argv], cwd, directory / log_dir, timeout,
                                      env=environment(gpu_uuid(index) if index is not None else None), cancel=cancel)
                record.update(process=process, status=process["status"])
    except Exception as exc:
        record.update(status="cancelled" if cancel is not None and cancel.is_set() else "failed",
                      error=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        record["finished_at"] = now()
        write_json(path, record)
    return record, directory
