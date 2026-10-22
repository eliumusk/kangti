"""Loop metrics: what the closed search actually produced, read from the disk.

Why recomputed rather than accumulated: the run directory is the evidence,
so metrics rebuild from the pool log and the reward reports the tools
already wrote. A killed run can be summarized after the fact, and the
numbers cannot drift from what is on disk.

Novelty uses the same first-seen rule as `tasks/tools/reuse_split.py`: a
sequence is fresh when no earlier run of this site submitted it, and a CDR3
is fresh when no earlier run's numbering side-product carries it.
"""
from pathlib import Path

from .budget import gpu_seconds
from .pool import Pool
from utils import write_json


def compute(run_dir, history=None):
    """The loop's own counters for one run directory."""
    run_dir = Path(run_dir)
    pool = Pool(run_dir / "workers" / "loop").rebuild()
    history = history or {}
    history_sequences = set(history.get("sequences") or [])
    history_cdr3s = set(history.get("cdr3s") or [])

    records = pool.ordered
    scored = [record for record in records if record["scored"]]
    evaluated = [record for record in scored if record["scored"]["status"] in ("pass", "fail")]
    passed = [record for record in evaluated if record["scored"]["status"] == "pass"]
    fresh_passed = [record for record in passed if record["sequence"] not in history_sequences]
    fresh_cdr3_passed = [record for record in passed
                         if record["cdr3"] and record["cdr3"] not in history_cdr3s]
    sequences = [record["sequence"] for record in records]

    by_operator = {}
    zero_yield_calls = 0
    for record in records:
        operator = record["operator"] or "unknown"
        stats = by_operator.setdefault(operator, {"proposed": 0, "passed": 0, "calls": 0, "zero_yield_calls": 0})
        stats["proposed"] += 1
        if (record["scored"] or {}).get("status") == "pass":
            stats["passed"] += 1
    for operator, stats in by_operator.items():
        calls = {}
        for record in records:
            if (record["operator"] or "unknown") != operator:
                continue
            calls.setdefault(record["round"], []).append(record)
        stats["zero_yield_calls"] = sum(
            1 for group in calls.values()
            if not any((record["scored"] or {}).get("status") == "pass" for record in group))
        stats["calls"] = len(calls)
        zero_yield_calls += stats["zero_yield_calls"]

    gpu = gpu_seconds(run_dir)
    stage_i_dead = sum(1 for record in evaluated if record["scored"].get("short_circuited"))
    return {
        "run": run_dir.name,
        "proposed": len(records),
        "submitted": len(records),
        "pending": len(pool.unscored()),
        "evaluated": len(evaluated),
        "passed": len(passed),
        "fresh_passed": len(fresh_passed),
        "fresh_cdr3_passed": len(fresh_cdr3_passed),
        "stage_i_survival": (len(evaluated) - stage_i_dead) / len(evaluated) if evaluated else None,
        "duplicate_sequence_rate": (1 - len(set(sequences)) / len(sequences)) if sequences else 0.0,
        "reused_sequence_rate": (sum(1 for record in records if record["sequence"] in history_sequences)
                                 / len(records)) if records else 0.0,
        "zero_yield_operator_calls": zero_yield_calls,
        "gpu_seconds": gpu,
        "candidates_per_gpu_hour": (len(evaluated) / (gpu / 3600)) if gpu > 0 else None,
        "operators": {operator: {key: stats[key] for key in ("proposed", "passed", "calls", "zero_yield_calls")}
                      for operator, stats in sorted(by_operator.items())},
        "history_runs": history.get("runs") or 0,
    }


def write_metrics(run_dir, metrics):
    path = Path(run_dir) / "workers" / "loop" / "metrics.json"
    write_json(path, metrics)
    return path


def summary_markdown(metrics, site=None):
    """The human page the run README points at."""
    lines = [f"# Loop summary: {metrics['run']}", ""]
    if site:
        lines.append(f"- Site: `{site}`")
    lines += ["- Start with [`run.json`](run.json) for status and budget.",
              "- Read [`workers/loop/pool.jsonl`](workers/loop/pool.jsonl) for the candidate event stream.",
              ""]
    rows = [("proposed", metrics["proposed"]), ("evaluated", metrics["evaluated"]),
            ("passed", metrics["passed"]), ("fresh passed", metrics["fresh_passed"]),
            ("fresh CDR3 passed", metrics["fresh_cdr3_passed"]),
            ("pending", metrics["pending"])]
    lines.append("| metric | value |")
    lines.append("|---|---|")
    lines += [f"| {name} | {value} |" for name, value in rows]
    lines.append("")
    survival = metrics["stage_i_survival"]
    lines.append(f"- Stage-I survival: {f'{survival:.1%}' if survival is not None else 'n/a'}")
    lines.append(f"- Duplicate sequence rate: {metrics['duplicate_sequence_rate']:.1%}")
    lines.append(f"- Reused (historical) sequence rate: {metrics['reused_sequence_rate']:.1%}")
    lines.append(f"- Zero-yield operator calls: {metrics['zero_yield_operator_calls']}")
    per_hour = metrics["candidates_per_gpu_hour"]
    lines.append(f"- Candidates per GPU-hour: {f'{per_hour:.2f}' if per_hour is not None else 'n/a'}")
    lines.append("")
    lines.append("| operator | proposed | passed | calls | zero-yield calls |")
    lines.append("|---|---|---|---|---|")
    for operator, stats in metrics["operators"].items():
        lines.append(f"| {operator} | {stats['proposed']} | {stats['passed']} | "
                     f"{stats['calls']} | {stats['zero_yield_calls']} |")
    lines.append("")
    return "\n".join(lines)


def write_summary(run_dir, metrics, site=None):
    path = Path(run_dir) / "summary.md"
    path.write_text(summary_markdown(metrics, site))
    return path
