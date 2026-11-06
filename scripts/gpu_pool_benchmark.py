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
from lab.tools import ToolService, science_registry
from lab.tools.chai import chai_registry
from lab.tools.esmfold2 import esmfold2_registry
from lab.tools.mol1 import mol1_registry
from utils import file_hash, read_json, write_json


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
    structure.parent.mkdir()
    shutil.copyfile(ROOT / site["structure_file"], structure)
    return lab, experiment, site, structure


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
    if args.repeat < 1 or args.batch < 1 or (args.model != "af3" and args.batch != 1):
        parser.error("repeat/batch must be positive; batch > 1 is only supported for AF3")
    root = args.workspace.resolve()
    root.mkdir(parents=True, exist_ok=False)
    lab, experiment, site, structure = prepare(root / "campaign", args.target)
    tool = "predict" if args.model == "af3" else args.model
    if args.model == "af3":
        registry, action = science_registry(), "predict"
        payload = {"sequence": [site["seed_binder_sequence"]] * args.batch}
    elif args.model == "bindcraft2":
        from lab.tools.bindcraft2 import bindcraft2_registry
        registry, action = bindcraft2_registry(), "design"
        payload = {"max_trajectories": args.trajectories, "final_designs": args.final_designs}
    else:
        registry = {"mol1": mol1_registry, "chai": chai_registry,
                    "esmfold2": esmfold2_registry}[args.model]()
        action = "predict"
        payload = {"structure": "inputs/seed-complex.pdb", "seed": args.seed}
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
                run = ToolService(lab, registry).run(
                    tool, action, payload, experiment_id=experiment.id)
                record.update(tool_run_id=run.id, status=run.status,
                              outputs=run.outputs, error=run.error)
            except Exception as exc:
                record.update(status="error", error=f"{type(exc).__name__}: {exc}")
            record.update(finished_at=now(), elapsed_seconds=round(time.monotonic() - started, 3))
            manifest["runs"].append(record)
            write_json(output, manifest)
    manifest["finished_at"] = now()
    manifest["elapsed_seconds"] = round(sum(row["elapsed_seconds"] for row in manifest["runs"]), 3)
    write_json(output, manifest)
    print(json.dumps(manifest, ensure_ascii=False))
    return 0 if all(row["status"] == "completed" for row in manifest["runs"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
