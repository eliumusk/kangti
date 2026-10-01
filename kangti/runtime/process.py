"""Bounded subprocesses and cooperative GPU leases; no shell interpolation."""
import contextlib
import fcntl
import os
from pathlib import Path
import signal
import subprocess
import threading
import time

from kangti.io import now, write_json


def run_process(argv, cwd, log_dir, timeout, stdin=None, env=None, cancel=None):
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    result = {"argv": argv, "cwd": str(cwd), "started_at": now()}
    proc = None
    interrupted = threading.Event()
    previous_handler = None
    # A managed Python evaluator may itself launch a new process group. Relay
    # its parent's TERM through this boundary instead of abandoning that group.
    relay = bool(os.environ.get("KANGTI_MANAGED_CHILD")) and threading.current_thread() is threading.main_thread()
    if relay:
        previous_handler = signal.getsignal(signal.SIGTERM)
        signal.signal(signal.SIGTERM, lambda *_: interrupted.set())
    child_env = dict(os.environ if env is None else env)
    child_env["KANGTI_MANAGED_CHILD"] = "1"
    try:
        with (log_dir / "stdout.jsonl").open("wb") as out, (log_dir / "stderr.log").open("wb") as err:
            with (log_dir / "stdin.txt").open("w+") as inp:
                inp.write(stdin or "")
                inp.seek(0)
                proc = subprocess.Popen(argv, cwd=cwd, env=child_env, stdin=inp, stdout=out,
                                        stderr=err, start_new_session=True)
                deadline = started + timeout
                status = "completed"
                while proc.poll() is None:
                    if interrupted.is_set() or (cancel and cancel.is_set()) or time.monotonic() >= deadline:
                        status = "cancelled" if interrupted.is_set() or (cancel and cancel.is_set()) else "timeout"
                        try:
                            os.killpg(proc.pid, signal.SIGTERM)
                        except ProcessLookupError:
                            pass
                        try:
                            proc.wait(timeout=1 if relay else 3)
                        except subprocess.TimeoutExpired:
                            pass
                        # Kill remaining members even if the group leader has exited.
                        try:
                            os.killpg(proc.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        proc.wait()
                        break
                    time.sleep(0.1)
                result.update(status=status if status != "completed" or proc.returncode == 0 else "failed",
                              returncode=proc.returncode)
    except OSError as exc:
        result.update(status="launch_error", error=str(exc), returncode=None)
    finally:
        if relay:
            signal.signal(signal.SIGTERM, previous_handler)
        result.update(finished_at=now(), elapsed_seconds=round(time.monotonic() - started, 3))
        write_json(log_dir / "process.json", result)
    return result


def gpu_free_memory(index):
    result = subprocess.run(["nvidia-smi", f"--id={index}", "--query-gpu=memory.free",
                             "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return int(result.stdout.strip())


@contextlib.contextmanager
def gpu_lease(root, ids, timeout, minimum_free_mb=12000, cancel=None):
    if not ids:
        yield None
        return
    deadline = time.monotonic() + timeout
    locks = Path(root) / "shared" / "locks"
    locks.mkdir(parents=True, exist_ok=True)
    while time.monotonic() < deadline:
        if cancel and cancel.is_set():
            raise RuntimeError("GPU wait cancelled")
        for index in ids:
            f = (locks / f"gpu-{int(index)}.lock").open("a+")
            try:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                if gpu_free_memory(index) < minimum_free_mb:
                    f.close()
                    continue
            except BlockingIOError:
                f.close()
                continue
            except Exception:
                f.close()
                raise
            try:
                yield index
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
                f.close()
            return
        time.sleep(0.3)
    raise TimeoutError("No GPU lease available within the budget")
