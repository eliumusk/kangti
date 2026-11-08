"""Start a health-checked, explicitly scoped group of compute workers."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from gpu_pool import COMPUTE_IMAGE, host_spec, remote, start_worker
from kernel.config import load_config


def cuda_probe(host, index):
    code = "import ctypes; raise SystemExit(ctypes.CDLL('libcuda.so.1').cuInit(0))"
    if host["name"] == socket.gethostname():
        command = [sys.executable, "-c", code]
    else:
        command = ["docker", "run", "--rm", "--gpus", f"device={index}",
                   "--entrypoint", "python3.12", COMPUTE_IMAGE, "-c", code]
    try:
        if host["name"] == socket.gethostname():
            result = subprocess.run(command, capture_output=True, text=True, timeout=30,
                                    env=os.environ | {"CUDA_VISIBLE_DEVICES": str(index)})
        else:
            result = remote(host["ip"], command, timeout=40)
        return result.returncode
    except (OSError, subprocess.SubprocessError) as exc:
        return str(exc)


def gpu_health(host):
    command = ["nvidia-smi", "--query-gpu=index,memory.free,utilization.gpu",
               "--format=csv,noheader,nounits"]
    if host["name"] == socket.gethostname():
        result = subprocess.run(command, capture_output=True, text=True, timeout=15)
    else:
        result = remote(host["ip"], command, timeout=20)
    if result.returncode and not result.stdout.strip():
        raise RuntimeError(f"{host['name']}: {result.stderr.strip()}")
    rows = {}
    for line in result.stdout.strip().splitlines():
        try:
            index, free, utilization = [int(value.strip()) for value in line.split(",")]
        except ValueError:
            continue
        rows[index] = {"free_mb": free, "utilization": utilization}
    with ThreadPoolExecutor(max_workers=4) as pool:
        statuses = list(pool.map(lambda index: cuda_probe(host, index), rows))
    for index, status in zip(rows, statuses):
        rows[index]["cuda_error"] = status
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hosts", help="Comma-separated registered host names; default all")
    parser.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    parser.add_argument("--model", choices=("process", "mol1", "esmfold2", "chai"), default="process")
    parser.add_argument("--instances-per-gpu", type=int, default=1)
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--token-file", type=Path, required=True)
    parser.add_argument("--workers-dir", type=Path, required=True)
    parser.add_argument("--run-name", required=True)
    parser.add_argument("--parallel-launches", type=int, default=4)
    args = parser.parse_args(argv)
    if not 1 <= args.instances_per_gpu <= 4:
        parser.error("instances-per-gpu must be 1..4")
    hosts = [host_spec(name) for name in args.hosts.split(",")] if args.hosts else load_config()["hosts"]
    gpu_ids = [int(value) for value in args.gpus.split(",")]
    memory = {"process": 20000, "mol1": 8192, "esmfold2": 12288, "chai": 16384}[args.model]
    occupied = set()
    for path in args.workers_dir.glob("*.json"):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if record.get("status") != "stopped" and record.get("host", {}).get("name"):
            occupied.add((record["host"]["name"], record["gpu"], record.get("resident_model")))
    plans = []
    for host in hosts:
        try:
            health = gpu_health(host)
        except Exception as exc:
            plans.append({"host": host["name"], "status": "skipped", "error": str(exc)})
            continue
        for index in gpu_ids:
            if index >= host["gpus"]:
                continue
            if any(host_name == host["name"] and gpu == index
                   for host_name, gpu, _ in occupied):
                plans.append({"host": host["name"], "gpu": index, "status": "skipped",
                              "reason": "worker already registered"})
                continue
            info = health.get(index)
            if info is None or info["cuda_error"]:
                plans.append({"host": host["name"], "gpu": index, "status": "skipped",
                              "reason": f"GPU query/CUDA init failed: {info.get('cuda_error') if info else 'unknown'}"})
            elif info["free_mb"] < memory:
                plans.append({"host": host["name"], "gpu": index, "status": "skipped",
                              "reason": f"insufficient free memory: {info['free_mb']} < {memory}"})
            else:
                for instance in range(args.instances_per_gpu):
                    plans.append({"host": host["name"], "gpu": index, "instance": instance,
                                  "status": "selected", "health": info})
    summary = {"model": args.model, "instances_per_gpu": args.instances_per_gpu,
               "started": [], "skipped": [], "failed": []}

    def start(plan):
        if plan["status"] != "selected":
            return {"host": plan["host"], "gpu": plan.get("gpu"), "status": "skipped",
                    "reason": plan.get("reason", plan.get("error"))}
        instance = plan["instance"]
        arguments = argparse.Namespace(
            host=plan["host"], gpu=plan["gpu"], endpoint=args.endpoint,
            token_file=args.token_file, workers_dir=args.workers_dir, run_name=args.run_name,
            capability=[args.model] if args.model != "process" else [],
            resident=None if args.model == "process" else args.model,
            share_group=f"{args.model}-packed" if args.instances_per_gpu > 1 else None,
            instance=chr(97 + instance) if args.instances_per_gpu > 1 else None,
        )
        try:
            start_worker(arguments)
            return {"host": plan["host"], "gpu": plan["gpu"], "instance": instance,
                    "status": "started"}
        except Exception as exc:
            return {"host": plan["host"], "gpu": plan["gpu"], "instance": instance,
                    "status": "failed", "error": f"{type(exc).__name__}: {exc}"}

    with ThreadPoolExecutor(max_workers=args.parallel_launches) as pool:
        for result in pool.map(start, plans):
            summary[{"started": "started", "skipped": "skipped", "failed": "failed"}[result["status"]]].append(result)
    args.workers_dir.mkdir(parents=True, exist_ok=True)
    path = args.workers_dir / f"fleet-{args.model}-{args.instances_per_gpu}x-{int(time.time())}.json"
    path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"model": args.model, "started": len(summary["started"]),
                      "skipped": len(summary["skipped"]), "failed": len(summary["failed"]),
                      "manifest": str(path)}, ensure_ascii=False))
    return 1 if summary["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
