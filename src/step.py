"""One recorded compute step: output directory, GPU lease, timeout and record.

Both agent-facing entry points (`tools.py` for the built-in science commands,
`generate.py` for the frozen generators) run every call through here, so there
is exactly one place that decides what a step record contains and when a GPU is
reserved. The record is written before the work starts and again when it ends,
so a killed or crashed step still leaves evidence behind.
"""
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
    try:
        with gpu_lease(Path(root), list(gpus), lease_timeout, minimum_free_mb, cancel, host=record["host"]) as index:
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
