"""Compare real agent campaigns from journals, launches and GPU samples."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lab import Lab
from lab.audit import audit
from utils import read_json, write_json


def seconds(start, end):
    return round((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds(), 3)


def summarize(root, host, monitor_path):
    root = Path(root).resolve()
    lab = Lab.open(root)
    report = audit(root, history_roots=[], current_roots=[root])
    launch = read_json(root / "launch-latest.json") if (root / "launch-latest.json").is_file() else {}
    tools = list(lab.memory.tool_runs.values())
    evaluations = list(lab.memory.evaluations.values())
    verdicts = Counter(item.verdict if item.status == "completed" and item.verdict is not None
                       else "engineering_failed" for item in evaluations)
    started = {}
    wall = Counter()
    for event in lab.journal.read():
        data = event["data"]
        if event["type"] == "tool_started":
            started[data["tool_run"]["id"]] = (data["tool_run"]["tool"], event["at"])
        elif event["type"] == "tool_completed":
            tool_run_id = data["tool_run_id"]
            if tool_run_id in started:
                tool, at = started[tool_run_id]
                wall[tool] += seconds(at, data["completed_at"])
    steps = []
    for pattern in ("**/step.json", "**/call.json"):
        for path in root.glob(pattern):
            try:
                record = read_json(path)
            except (OSError, ValueError):
                continue
            if record.get("started_at") and record.get("finished_at"):
                steps.append(record)
    gpu_seconds = sum(seconds(record["leased_at"], record["finished_at"])
                      for record in steps if record.get("leased_at") and record.get("finished_at"))
    queue_seconds = sum(seconds(record["started_at"], record["leased_at"])
                        for record in steps if record.get("leased_at") and record.get("started_at"))
    hosts = Counter(record.get("host") for record in steps if record.get("host"))
    samples = []
    if monitor_path.is_file():
        for line in monitor_path.read_text().splitlines():
            row = json.loads(line)
            if row.get("host") == host and "utilization" in row:
                if not launch or launch.get("started_at", "") <= row["at"] <= launch.get("finished_at", "9999"):
                    samples.append(row)
    return {
        "launch": launch,
        "candidates": report["candidates"],
        "unique_sequences": report["unique_sequences"],
        "evaluated": report["evaluated"],
        "pass": report["pass"],
        "unique_pass_sequences": report["unique_pass_sequences"],
        "effective_independent_pass_full": report["effective_independent"]["pass_full"]["effective"],
        "one_shot_share": report["polish"]["one_shot_share"],
        "pass_rate": report["pass_rate"],
        "verdicts": dict(verdicts),
        "pending_evaluations": report["pending_evaluations"],
        "tool_status": dict(Counter(run.status for run in tools)),
        "tool_counts": dict(Counter(run.tool for run in tools)),
        "tool_wall_seconds": dict(wall),
        "gpu_lease_seconds": round(gpu_seconds, 3),
        "queue_seconds": round(queue_seconds, 3),
        "execution_hosts": dict(hosts),
        "reward": report["reward"],
        "gpu_samples": {
            "count": len(samples),
            "mean_utilization_pct": round(statistics.mean(row["utilization"] for row in samples), 2)
                                   if samples else None,
            "active_gpu_sample_share": round(sum(row["utilization"] > 0 for row in samples) / len(samples), 4)
                                         if samples else None,
            "max_memory_mb": max((row["memory_mb"] for row in samples), default=None),
        },
        "notes": "Timeout/incomplete sessions are not scientific passes. Candidate trajectories are not identical and this is one engineering A/B smoke, not a causal quality proof.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--pooled", type=Path, required=True)
    parser.add_argument("--monitor", type=Path, required=True)
    parser.add_argument("--legacy-host", default="GPU-node005-2404")
    parser.add_argument("--pooled-host", default="GPU-node006-2404")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    result = {
        "legacy": summarize(args.legacy, args.legacy_host, args.monitor),
        "pooled": summarize(args.pooled, args.pooled_host, args.monitor),
    }
    write_json(args.output, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
