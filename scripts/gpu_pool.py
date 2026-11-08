"""Manage explicitly scoped experimental compute workers; never touch other jobs."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import signal
import socket
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kernel.pool import ComputeClient
from kernel.config import load_config
from kernel.utils import now, read_json, write_json

SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8"]
COMPUTE_IMAGE = "kangti-compute:20261107-r6"


def remote(ip, argv, timeout=30):
    attempts = 1 if list(argv[:2]) == ["docker", "run"] else 3
    for attempt in range(attempts):
        try:
            result = subprocess.run([*SSH, ip, shlex.join([str(item) for item in argv])],
                                    capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            if attempt + 1 == attempts:
                raise
        else:
            transient = any(text in result.stderr for text in
                            ("Connection closed", "Connection timed out", "Connection reset"))
            if result.returncode == 0 or not transient or attempt + 1 == attempts:
                return result
        time.sleep(0.5 * (attempt + 1))


def host_spec(name):
    for host in load_config()["hosts"]:
        if name in (host["name"], host["ip"]):
            return host
    raise ValueError(f"unknown registered host: {name}")


def start_worker(args):
    host = host_spec(args.host)
    local = host["name"] == socket.gethostname()
    if args.share_group and not args.instance:
        raise ValueError("shared GPU workers need an explicit instance name")
    label = f"{host['name']}-gpu{args.gpu}" + (f"-{args.instance}" if args.instance else "")
    record_path = args.workers_dir.resolve() / f"{label}.json"
    if record_path.exists():
        previous = read_json(record_path)
        if previous.get("status") != "stopped":
            raise ValueError(f"worker record already exists: {record_path}; stop it before restarting")
        archive = record_path.with_name(f"{label}-stopped-{int(time.time())}.json")
        record_path.replace(archive)
    args.workers_dir.mkdir(parents=True, exist_ok=True)
    token_file = Path(args.token_file).resolve()
    if not token_file.is_file():
        raise ValueError("compute token file is missing")
    python = ROOT / "assets/envs" / (args.resident or "biology") / "bin/python"
    worker_argv = ["-m", "compute.worker", "--gpu", str(args.gpu),
                   "--host", host["name"], "--endpoint", args.endpoint,
                   "--token-file", str(token_file)]
    for capability in args.capability:
        worker_argv += ["--capability", capability]
    if args.resident:
        worker_argv += ["--resident", args.resident]
    if args.share_group:
        worker_argv += ["--share-group", args.share_group]
    log_path = args.workers_dir / f"{label}.log"
    record = {"manager": "gpu_pool", "host": host, "gpu": args.gpu,
              "resident_model": args.resident, "share_group": args.share_group,
              "endpoint": args.endpoint, "started_at": now(), "status": "starting",
              "log": str(log_path)}
    if local:
        environment = os.environ | {
            "PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1",
            "KANGTI_HOST": host["name"],
        }
        with log_path.open("w", encoding="utf-8") as log:
            process = subprocess.Popen([str(python), *worker_argv],
                                       cwd=ROOT, env=environment, stdin=subprocess.DEVNULL,
                                       stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        record.update(pid=process.pid, pgid=process.pid)
    else:
        result = remote(host["ip"], ["nvidia-smi", f"--id={args.gpu}",
                                    "--query-gpu=uuid", "--format=csv,noheader"])
        if result.returncode:
            raise RuntimeError(f"GPU health check failed: {result.stderr.strip()}")
        uuid = result.stdout.strip()
        worker_argv += ["--gpu-uuid", uuid]
        name = f"kangti-pool-{args.run_name}-{label}".replace("_", "-")
        image = COMPUTE_IMAGE
        command = [
            "docker", "run", "-d", "--init", "--name", name,
            "--user", f"{os.getuid()}:{os.getgid()}", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--read-only", "--network", "bridge",
            "--pids-limit", "2048", "--memory", "24g", "--cpus", "8", "--shm-size", "8g",
            "--tmpfs", "/tmp:rw,nosuid,nodev,size=4g", "--gpus", f"device={args.gpu}",
            "--mount", f"type=bind,src={ROOT},dst={ROOT},readonly",
            "--mount", f"type=bind,src={ROOT / 'runs'},dst={ROOT / 'runs'}",
            "--mount", f"type=bind,src={ROOT / 'assets/cache'},dst={ROOT / 'assets/cache'}",
            "--mount", f"type=bind,src={ROOT / 'assets/locks'},dst={ROOT / 'assets/locks'}",
            "--env", f"PYTHONPATH={ROOT / 'src'}", "--env", "PYTHONDONTWRITEBYTECODE=1",
            "--env", "HOME=/tmp", "--env", "USER=kangti", "--env", "LOGNAME=kangti",
            "--workdir", str(ROOT),
        ]
        if args.resident == "esmfold2":
            cuda13 = ROOT / "assets/envs/esmfold2/lib/python3.12/site-packages/nvidia/cu13/lib"
            command.extend(["--env", f"LD_LIBRARY_PATH={cuda13}"])
        command.extend([
            "--entrypoint", str(python) if args.resident else "/usr/bin/python3.12",
            image, *worker_argv,
        ])
        for _ in range(2):
            result = remote(host["ip"], command, timeout=60)
            if result.returncode == 0:
                break
            existing = remote(host["ip"], ["docker", "ps", "-a", "--filter", f"name=^/{name}$",
                                          "--format", "{{.ID}}"])
            if existing.stdout.strip():
                result = existing
                break
        if result.returncode:
            raise RuntimeError(f"remote worker launch failed: {result.stderr.strip()}")
        record.update(container=name, container_id=result.stdout.strip(), image=image)
    write_json(record_path, record)
    print(json.dumps({"record": str(record_path), **record}, ensure_ascii=False))
    return 0


def stop_worker(args):
    record_path = args.record.resolve()
    record = read_json(record_path)
    if record.get("manager") != "gpu_pool":
        raise ValueError("not a gpu_pool worker record")
    if "container" in record:
        result = remote(record["host"]["ip"], ["docker", "stop", "--time", "15", record["container"]],
                        timeout=30)
        if result.returncode and "No such container" not in result.stderr:
            raise RuntimeError(result.stderr.strip())
        logs = remote(record["host"]["ip"], ["docker", "logs", record["container"]])
        Path(record["log"]).write_text(logs.stdout + logs.stderr, encoding="utf-8")
        result = remote(record["host"]["ip"], ["docker", "rm", record["container"]])
        if result.returncode and "No such container" not in result.stderr:
            raise RuntimeError(result.stderr.strip())
    else:
        try:
            os.killpg(record["pgid"], signal.SIGTERM)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            result = subprocess.run(["ps", "-o", "stat=", "-p", str(record["pid"])],
                                    capture_output=True, text=True)
            state = result.stdout.strip()
            if result.returncode or not state or state.startswith("Z"):
                break
            time.sleep(0.1)
        else:
            try:
                os.killpg(record["pgid"], signal.SIGKILL)
            except ProcessLookupError:
                pass
            time.sleep(0.5)
            result = subprocess.run(["ps", "-o", "stat=", "-p", str(record["pid"])],
                                    capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip() and not result.stdout.strip().startswith("Z"):
                raise RuntimeError(f"worker {record['pid']} did not stop; refusing a replacement")
    record.update(status="stopped", stopped_at=now())
    write_json(record_path, record)
    print(json.dumps({"record": str(record_path), "status": "stopped"}))
    return 0


def stop_all(args):
    failures, stopped = [], []
    for path in sorted(args.workers_dir.glob("*.json")):
        record = read_json(path)
        if record.get("manager") != "gpu_pool" or record.get("status") == "stopped":
            continue
        try:
            stop_worker(argparse.Namespace(record=path))
            stopped.append(str(path))
        except Exception as exc:
            failures.append({"record": str(path), "error": str(exc)})
    print(json.dumps({"stopped": len(stopped), "failures": failures}, ensure_ascii=False))
    return 1 if failures else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start-worker")
    start.add_argument("--host", required=True)
    start.add_argument("--gpu", type=int, required=True)
    start.add_argument("--endpoint", required=True)
    start.add_argument("--token-file", type=Path, required=True)
    start.add_argument("--workers-dir", type=Path, required=True)
    start.add_argument("--run-name", required=True)
    start.add_argument("--capability", action="append", default=[])
    start.add_argument("--resident", choices=("esmfold2", "mol1", "chai"))
    start.add_argument("--share-group")
    start.add_argument("--instance")
    start.set_defaults(function=start_worker)
    stop = commands.add_parser("stop-worker")
    stop.add_argument("--record", type=Path, required=True)
    stop.set_defaults(function=stop_worker)
    stop_many = commands.add_parser("stop-all")
    stop_many.add_argument("--workers-dir", type=Path, required=True)
    stop_many.set_defaults(function=stop_all)
    status = commands.add_parser("status")
    status.add_argument("--endpoint", required=True)
    status.add_argument("--token-file", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "status":
        client = ComputeClient(args.endpoint, args.token_file.read_text().strip())
        print(json.dumps(client.status(), ensure_ascii=False, indent=2))
        return 0
    return args.function(args)


if __name__ == "__main__":
    raise SystemExit(main())
