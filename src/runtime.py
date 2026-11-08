"""Cancellable subprocesses, optional timeouts and cooperative GPU leases."""
import contextlib
import fcntl
import os
from pathlib import Path
import signal
import socket
import subprocess
import threading
import time

from utils import now, write_json


def run_process(argv, cwd, log_dir, timeout, stdin=None, env=None, cancel=None, stdout_name="stdout.jsonl"):
    from lab.cancellation import Cancellation
    cancel = Cancellation(cancel)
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
        with (log_dir / stdout_name).open("wb") as out, (log_dir / "stderr.log").open("wb") as err:
            with (log_dir / "stdin.txt").open("w+") as inp:
                inp.write(stdin or "")
                inp.seek(0)
                proc = subprocess.Popen(argv, cwd=cwd, env=child_env, stdin=inp, stdout=out,
                                        stderr=err, start_new_session=True)
                deadline = started + timeout if timeout is not None else None
                status = "completed"
                while proc.poll() is None:
                    if interrupted.is_set() or (cancel and cancel.is_set()) or (deadline is not None and time.monotonic() >= deadline):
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


def cache_environment(env, root):
    for key, folder in (("HF_HOME", "huggingface"), ("TORCH_HOME", "torch"),
                        ("XDG_CACHE_HOME", "xdg"), ("TRITON_CACHE_DIR", "triton"),
                        ("CUDA_CACHE_PATH", "cuda")):
        env[key] = str(Path(root) / "assets/cache" / folder)
    env["HOME"] = str(Path(root) / "assets/cache" / "home")
    return env


def gpu_process(root, argv, cwd, log_dir, timeout, environment, *, gpus=None,
                minimum_free_mb=None, host=None, queue_timeout=None, cancel=None):
    from lab.cancellation import Cancellation
    cancel = Cancellation(cancel)
    from compute.client import ComputeClient
    from settings import load_config
    config = load_config()
    gpus = list(config["gpu_ids"] if gpus is None else gpus)
    minimum_free_mb = config["minimum_free_gpu_mb"] if minimum_free_mb is None else minimum_free_mb
    client = ComputeClient.from_env()
    progress_file = os.environ.get("KANGTI_JOB_PROGRESS_FILE")
    if progress_file:
        write_json(progress_file, {"phase": "waiting:gpu"})
    if client is not None:
        child_environment = {key: str(value) for key, value in environment(None).items()
                             if not any(marker in key.upper() for marker in
                                        ("SECRET", "PASSWORD", "CREDENTIAL", "AUTH", "API_KEY", "TOKEN"))
                             or key == "KANGTI_COMPUTE_TOKEN_FILE"}
        job = client.run({"argv": [str(item) for item in argv], "cwd": str(cwd),
                          "log_dir": str(log_dir), "environment": child_environment,
                          "timeout_seconds": timeout,
                          "requires": (os.environ["KANGTI_COMPUTE_REQUIRE"].split(",")
                                       if os.environ.get("KANGTI_COMPUTE_REQUIRE") else ["process"]),
                          "minimum_free_mb": minimum_free_mb},
                         timeout=timeout + (queue_timeout or 0), cancel=cancel)
        result = job.get("result") or {"status": job["status"]}
        process = dict(result.get("process") or {"status": result["status"], "elapsed_seconds": 0})
        process.update({key: result[key] for key in ("host", "gpu_index", "gpu_uuid", "compute_worker_id")
                        if key in result})
        process["compute_job_id"] = job["id"]
        process["compute_status"] = job["status"]
        write_json(Path(log_dir) / "process.json", process)
        return process
    with gpu_lease(root, gpus, queue_timeout, minimum_free_mb, cancel, host=host) as index:
        if progress_file:
            write_json(progress_file, {"phase": "executing:af3"})
        uuid = subprocess.check_output(["nvidia-smi", f"--id={index}", "--query-gpu=uuid",
                                       "--format=csv,noheader"], text=True, timeout=10).strip()
        process = run_process([str(item) for item in argv], cwd, log_dir, timeout,
                              env=environment(uuid), cancel=cancel)
        process.update(host=host or socket.gethostname(), gpu_index=index, gpu_uuid=uuid)
        write_json(Path(log_dir) / "process.json", process)
        return process


def install_cancellation():
    """SIGINT/SIGTERM set the returned event; pair with restore_handlers."""
    cancel = threading.Event()
    handlers = {sig: signal.signal(sig, lambda *_: cancel.set()) for sig in (signal.SIGINT, signal.SIGTERM)}
    return cancel, handlers


def restore_handlers(handlers):
    for sig, handler in handlers.items():
        signal.signal(sig, handler)


@contextlib.contextmanager
def single_writer(directory):
    """Hold one output directory for one live call.

    `reward` is the only command that may return to an existing directory, so it is
    also the only one where a second call could race the first and interleave two
    versions of `metrics.json`. The lock is advisory but the interruption is loud.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".lock").open("a+") as handle:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError(f"{directory} is already in use by another call") from None
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


@contextlib.contextmanager
def gpu_lease(root, ids, timeout, minimum_free_mb=12000, cancel=None, host=None):
    if not ids:
        yield None
        return
    # assets/ 挂载在三台机器的同一 NFS 上且 local_lock=none（flock 网络范围生效），
    # 但 nvidia-smi 显存探测是本机的——锁名必须带主机名，否则不同机器的同号 GPU 互相阻塞。
    # 容器内 socket.gethostname() 是容器 ID，不可靠：host 由 run.py 在宿主机写入 context，
    # 或经 KANGTI_HOST 环境变量传入。
    host = host or os.environ.get("KANGTI_HOST") or socket.gethostname()
    deadline = time.monotonic() + timeout if timeout is not None else None
    locks = Path(root) / "assets" / "locks"
    locks.mkdir(parents=True, exist_ok=True)
    while deadline is None or time.monotonic() < deadline:
        if cancel and cancel.is_set():
            raise RuntimeError("GPU wait cancelled")
        for index in ids:
            f = (locks / f"gpu-{host}-{int(index)}.lock").open("a+")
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
