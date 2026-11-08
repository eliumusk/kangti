"""Run reproducible real-tool GPU benchmarks inside isolated lab workspaces."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lab import Lab
from lab.jobs import Jobs
from kernel.utils import file_hash, read_json, write_json


def now():
    return datetime.now(timezone.utc).isoformat()


class GpuMonitor:
    def __init__(self, path):
        self.path = path
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.stop.set()
        self.thread.join()

    def _run(self):
        with self.path.open("a", encoding="utf-8") as stream:
            while not self.stop.is_set():
                result = subprocess.run(
                    ["nvidia-smi", "--query-gpu=index,utilization.gpu,memory.used",
                     "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    for line in result.stdout.strip().splitlines():
                        index, utilization, memory = [int(value.strip()) for value in line.split(",")]
                        stream.write(json.dumps({"at": now(), "gpu": index,
                                                 "utilization": utilization, "memory_mb": memory}) + "\n")
                stream.flush()
                self.stop.wait(1.0)


def prepare(root, target):
    spec = read_json(ROOT / "targets" / target / "target.json")
    site = spec["targets"][0]
    lab = Lab.initialize(root, target, site["id"], kind="test")
    experiment = lab.start_experiment("Isolated GPU execution benchmark; no agent or scientific comparison")
    structure = lab.workspace.path("inputs/seed-complex.pdb")
    return lab, experiment, site, structure


def benchmark_request(model, experiment_id, batch_id, *, seed=0, trajectories=4, final_designs=1):
    if model == "bindcraft2":
        return {"operation": "generate.bindcraft2", "experiment": experiment_id,
                "parameters": {"max_trajectories": trajectories, "final_designs": final_designs}}
    return {"operation": "measure.esmfold2" if model == "esmfold2" else f"predict.{model}",
            "experiment": experiment_id, "refs": [batch_id],
            "parameters": {"seed": seed} if model in {"chai", "mol1"} else {}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--model", choices=("esmfold2", "mol1", "chai", "af3", "bindcraft2"), required=True)
    parser.add_argument("--target", default="arc-nl")
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--batch", type=int, default=1)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--trajectories", type=int, default=4)
    parser.add_argument("--final-designs", type=int, default=1)
    args = parser.parse_args(argv)
    if args.repeat < 1 or args.batch != 1:
        parser.error("repeat must be positive; one input per benchmark job")
    root = args.workspace.resolve()
    root.mkdir(parents=True, exist_ok=False)
    lab, experiment, site, structure = prepare(root / "campaign", args.target)
    batch = lab.register_batch(experiment.id, "imported", [{
        "sequence": site["seed_binder_sequence"], "structure_file": str(structure)}],
        source={"description": "Frozen benchmark seed"}, role="reference")
    payload = benchmark_request(args.model, experiment.id, batch.id, seed=args.seed,
                                trajectories=args.trajectories, final_designs=args.final_designs)
    manifest = {
        "model": args.model, "target": args.target, "site": site["id"],
        "repeat": args.repeat, "batch": args.batch, "seed": args.seed,
        "payload": payload, "source_sha256": file_hash(structure), "started_at": now(),
        "source_code": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                               text=True).strip(),
        "runs": [],
    }
    output = root / "benchmark.json"
    write_json(output, manifest)
    with GpuMonitor(root / "gpu-samples.jsonl"):
        for index in range(args.repeat):
            started = time.monotonic()
            record = {"index": index, "started_at": now()}
            try:
                jobs = Jobs(lab)
                run = jobs.submit(payload, new_attempt=True)
                while run.execution in {"queued", "running"}:
                    run = jobs.wait(run.id, timeout=30)
                record.update(job_id=run.id, status=run.execution,
                              outputs=run.result, error=run.error)
            except Exception as exc:
                record.update(status="error", error=f"{type(exc).__name__}: {exc}")
            record.update(finished_at=now(), elapsed_seconds=round(time.monotonic() - started, 3))
            manifest["runs"].append(record)
            write_json(output, manifest)
    manifest["finished_at"] = now()
    manifest["elapsed_seconds"] = round(sum(row["elapsed_seconds"] for row in manifest["runs"]), 3)
    write_json(output, manifest)
    print(json.dumps(manifest, ensure_ascii=False))
    return 0 if all(row["status"] == "succeeded" for row in manifest["runs"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
