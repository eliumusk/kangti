"""Cancellable subprocesses, optional timeouts and cooperative GPU leases."""
import contextlib
import fcntl
import os
from pathlib import Path
import signal
import subprocess
import threading
import time
import uuid

from utils import now, write_json


def run_process(argv, cwd, log_dir, timeout, stdin=None, env=None, cancel=None, stdout_name="stdout.jsonl"):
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


@contextlib.contextmanager
def gpu_lease(root, ids, timeout, minimum_free_mb=12000, cancel=None):
    if not ids:
        yield None
        return
    deadline = time.monotonic() + timeout if timeout is not None else None
    locks = Path(root) / "assets" / "locks"
    locks.mkdir(parents=True, exist_ok=True)
    while deadline is None or time.monotonic() < deadline:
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


def docker_command(root, config, work, argv):
    """A read-only project plus one writable run; credentials never enter artifacts."""
    root, work = Path(root), Path(work)
    options = config["docker"]
    name = "kangti-" + uuid.uuid4().hex
    command = ["docker", "run", "--rm", "--init", "--name", name, "-i",
        "--user", f"{os.getuid()}:{os.getgid()}", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges", "--read-only",
        "--pids-limit", str(options["pids_limit"]), "--memory", options["memory"],
        "--cpus", str(options["cpus"]), "--network", options["network"],
        "--tmpfs", "/tmp:rw,nosuid,nodev,size=1g",
        "--tmpfs", f"/home/codex:rw,nosuid,nodev,size=512m,uid={os.getuid()},gid={os.getgid()}",
        "--tmpfs", f"/home/codex/.codex:rw,nosuid,nodev,size=512m,uid={os.getuid()},gid={os.getgid()}",
        "--workdir", str(work), "--env", "HOME=/home/codex", "--env", "CODEX_HOME=/home/codex/.codex"]

    def mount(source, destination=None, writable=False):
        source = Path(source).resolve()
        destination = str(destination or source)
        if not source.exists() or "," in str(source) or "," in destination:
            raise ValueError(f"Invalid mount: {source}")
        command.extend(["--mount", f"type=bind,src={source},dst={destination}" + ("" if writable else ",readonly")])

    for entry in ("src", "prompts", "targets", "assets", "runs", "config.toml"):
        mount(root / entry)
    mount(work, writable=True)
    for entry in ("cache", "locks"):
        (root / "assets" / entry).mkdir(exist_ok=True)
        mount(root / "assets" / entry, writable=True)
    mount(work / "sessions", "/home/codex/.codex/sessions", writable=True)
    auth = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
    mount(auth / "auth.json", "/run/codex-auth.json")
    mount(auth / "config.toml", "/run/codex-config.toml")
    # The run snapshot is visible but cannot be changed by an exploratory script.
    mount(work / "context.json", "/run/kangti-context.json")
    environment = config["environment"] | config["toolbox"].get("environment", {}) | {
        "PYTHONPATH": str(root / "src") + ":" + str(root / "assets/envs/biology/lib/python3.12/site-packages"),
        "PYTHONDONTWRITEBYTECODE": "1", "KANGTI_CONTEXT": "/run/kangti-context.json",
        "HF_HOME": str(root / "assets/cache/huggingface"), "TORCH_HOME": str(root / "assets/cache/torch"),
        "XDG_CACHE_HOME": str(root / "assets/cache/xdg")}
    for key, value in environment.items():
        command.extend(["--env", f"{key}={value.format(root=root)}"])
    if config["gpu_ids"]:
        command.extend(["--gpus", '"device=' + ",".join(map(str, config["gpu_ids"])) + '"'])
    # Tools choose one leased GPU by UUID, independent of CUDA ordinal remapping.
    command.extend(["--env", "CUDA_VISIBLE_DEVICES="])
    setup = ('ln -s /run/codex-auth.json "$CODEX_HOME/auth.json" && '
             'ln -s /run/codex-config.toml "$CODEX_HOME/config.toml" && exec "$@"')
    command.extend(["--entrypoint", "sh", options["image"], "-c", setup, "kangti-codex", *argv])
    return command, name


def remove_container(name):
    try:
        result = subprocess.run(["docker", "rm", "-f", name], capture_output=True, text=True, timeout=15)
        return result.returncode == 0 or "No such container" in result.stderr
    except (OSError, subprocess.TimeoutExpired):
        return False
