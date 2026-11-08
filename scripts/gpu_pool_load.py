"""Drive independent lab workspaces through real tools for pool capacity tests."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from gpu_pool_benchmark import GpuMonitor, now, prepare, benchmark_request
from lab.jobs import Jobs
from kernel.utils import read_json, write_json


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--model", choices=("mol1", "esmfold2", "chai", "af3"), required=True)
    parser.add_argument("--sessions", type=int, default=6)
    parser.add_argument("--target", default="arc-nl")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args(argv)
    if args.sessions < 1:
        parser.error("sessions must be positive")
    root = args.workspace.resolve()
    root.mkdir(parents=True, exist_ok=False)
    manifest = {"model": args.model, "sessions": args.sessions,
                "target": args.target, "started_at": now(), "runs": []}
    output = root / "benchmark.json"
    write_json(output, manifest)

    def execute(index):
        started = time.monotonic()
        lab, experiment, site, structure = prepare(root / f"session-{index:03d}" / "campaign", args.target)
        batch = lab.register_batch(experiment.id, "imported", [{"sequence": site["seed_binder_sequence"],
                                   "structure_file": str(structure)}], source={"description": "Load-test seed"})
        payload = benchmark_request(args.model, experiment.id, batch.id, seed=args.seed)
        try:
            jobs = Jobs(lab)
            job = jobs.submit(payload)
            while job.execution in {"queued", "running"}:
                job = jobs.wait(job.id, 30)
            result = {"session": index, "status": job.execution, "outputs": job.result, "error": job.error}
        except Exception as exc:
            result = {"session": index, "status": "error", "error": f"{type(exc).__name__}: {exc}"}
        result["elapsed_seconds"] = round(time.monotonic() - started, 3)
        return result

    started = time.monotonic()
    with GpuMonitor(root / "gpu-samples.jsonl"), ThreadPoolExecutor(
            max_workers=args.sessions, thread_name_prefix="lab-load") as pool:
        for result in pool.map(execute, range(args.sessions)):
            manifest["runs"].append(result)
            write_json(output, manifest)
    manifest.update(finished_at=now(), elapsed_seconds=round(time.monotonic() - started, 3),
                    source_code=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                       text=True).strip())
    write_json(output, manifest)
    print(json.dumps({"model": args.model, "sessions": args.sessions,
                      "elapsed_seconds": manifest["elapsed_seconds"],
                      "status_counts": {status: sum(row["status"] == status for row in manifest["runs"])
                                        for status in {row["status"] for row in manifest["runs"]}},
                      "benchmark": str(output)}, ensure_ascii=False))
    return 0 if all(row["status"] == "succeeded" for row in manifest["runs"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
