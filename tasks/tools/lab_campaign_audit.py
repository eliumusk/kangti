"""Read-only audit of agent-native lab campaigns.

The headline pass count is not enough: a campaign can produce many unique sequences
inside one local basin. This tool reports exact-sequence freshness, CDR3 freshness,
parent concentration and pairwise diversity alongside the raw reward outcome.

Historical freshness is computed from prior top-level runs and archived run snapshots
for the same target. The scan extracts binder-length amino-acid strings from
sequence-bearing text artifacts; it does not read structure coordinates, modify
thresholds, journals, or reward outputs.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import itertools
import json
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from lab import Lab  # noqa: E402

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"
SEQUENCE_TEXT_GLOBS = ("*.json", "*.jsonl", "*.txt", "*.log", "*.md", "*.csv",
                       "*.fa", "*.fasta", "*.yaml", "*.yml", "*.out")


def parse_time(value):
    return datetime.fromisoformat(value) if value else None


def hamming(left, right):
    return sum(a != b for a, b in zip(left, right))


def edit_distance(left, right):
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for row, left_residue in enumerate(left, 1):
        current = [row]
        for column, right_residue in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[column] + 1,
                               previous[column - 1] + (left_residue != right_residue)))
        previous = current
    return previous[-1]


def distance_summary(values, distance, *, metric):
    values = list(values)
    pairs = list(itertools.combinations(values, 2))
    distances = [distance(left, right) for left, right in pairs]
    if not distances:
        return {}
    return {"metric": metric, "items": len(values), "unique_items": len(set(values)),
            "pairs": len(distances), "mean": round(statistics.mean(distances), 2),
            "median": statistics.median(distances), "min": min(distances),
            "max": max(distances)}


def pairwise(values):
    values = list(values)
    if len(values) < 2:
        return {}
    if len({len(value) for value in values}) != 1:
        return {}
    summary = distance_summary(values, hamming, metric="hamming")
    summary["unique"] = distance_summary(list(dict.fromkeys(values)), hamming,
                                         metric="hamming")
    return summary


def pairwise_full(values):
    values = list(values)
    if len(values) < 2:
        return {}
    if len({len(value) for value in values}) == 1:
        return distance_summary(values, hamming, metric="hamming")
    return distance_summary(values, edit_distance, metric="edit")


def target_spec(lab):
    path = ROOT / "targets" / lab.campaign.target / "target.json"
    spec = json.loads(path.read_text())
    selected = next((item for item in spec["targets"]
                     if item["id"] == lab.campaign.site), None)
    if selected is None:
        raise ValueError(f"unknown site {lab.campaign.site}")
    return selected


def historical_dirs(target, current_roots):
    runs = ROOT / "runs"
    current = {path.resolve() for path in current_roots}
    found = [path for path in runs.iterdir()
             if path.is_dir() and path.name != "archive"
             and path.resolve() not in current and target in path.name]
    archive = runs / "archive"
    if archive.is_dir():
        for bucket in archive.iterdir():
            if not bucket.is_dir() or bucket.name == "studies":
                continue
            found.extend(path for path in bucket.iterdir()
                         if path.is_dir() and path.name[:8].isdigit()
                         and path.name[8:9] == "-" and target in path.name
                         and path.resolve() not in current)
    return sorted(set(found))


def historical_sequences(target, length, current_roots):
    directories = historical_dirs(target, current_roots)
    if not directories:
        return set()
    pattern = f"[{AMINO_ACIDS}]{{{length}}}"
    text_globs = [f"--glob={item}" for item in SEQUENCE_TEXT_GLOBS]
    command = ["rg", "-o", "--no-filename", "--no-messages", "--max-filesize", "20M",
               *text_globs, pattern, *[str(path) for path in directories]]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr.strip() or "historical sequence scan failed")
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


def final_evaluation(lab, candidate_id):
    completed = [item for item in lab.memory.evaluations_for(candidate_id=candidate_id)
                 if item.status == "completed"]
    if not completed:
        return None
    return max(completed, key=lambda item: (item.completed_at or "", item.id))


def lineage(candidate):
    if candidate.parent_ids:
        return candidate.parent_ids[0]
    for source in (candidate.origin, candidate.metadata):
        for key in ("parent_id", "parent", "source_candidate", "parent_family",
                    "pose", "design_backbone"):
            value = source.get(key)
            if isinstance(value, str) and value:
                return value
    return "unknown"


def reward_timing(lab):
    calls = []
    for path in (lab.workspace.root / "artifacts" / "reward-runs").glob("**/call.json"):
        try:
            record = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        process = record.get("process") or {}
        elapsed = process.get("elapsed_seconds")
        if isinstance(elapsed, (int, float)):
            calls.append({"path": path.relative_to(lab.workspace.root).as_posix(),
                          "elapsed_seconds": elapsed, "status": process.get("status")})
    return {"completed_calls": sum(item["status"] == "completed" for item in calls),
            "failed_calls": sum(item["status"] == "failed" for item in calls),
            "gpu_seconds": round(sum(item["elapsed_seconds"] for item in calls
                                     if item["status"] == "completed"), 1),
            "calls": calls}


def audit(root, *, history_cache=None, current_roots=()):
    lab = Lab.open(root)
    spec = target_spec(lab)
    binder_length = len(spec["seed_binder_sequence"])
    cdr3_positions = spec.get("cdr3_positions") or []
    cache = history_cache if history_cache is not None else {}
    cache_key = (lab.campaign.target, binder_length)
    if cache_key not in cache:
        cache[cache_key] = historical_sequences(
            lab.campaign.target, binder_length, current_roots)
    history = cache[cache_key]
    history_cdr3 = {sequence[cdr3_positions[0] - 1:cdr3_positions[-1]]
                    for sequence in history
                    if len(sequence) == binder_length and cdr3_positions}

    candidates = list(lab.memory.candidates.values())
    evaluations = list(lab.memory.evaluations.values())
    final = {candidate.id: final_evaluation(lab, candidate.id) for candidate in candidates}
    evaluated = [candidate for candidate in candidates if final[candidate.id] is not None]
    passed = [candidate for candidate in evaluated
              if final[candidate.id].verdict == "pass"]
    fresh = [candidate for candidate in passed if candidate.sequence not in history]
    fresh_cdr3 = [candidate for candidate in fresh if not cdr3_positions or
                  candidate.sequence[cdr3_positions[0] - 1:cdr3_positions[-1]]
                  not in history_cdr3]

    def cdr3(candidate):
        return (candidate.sequence[cdr3_positions[0] - 1:cdr3_positions[-1]]
                if cdr3_positions else candidate.sequence)

    parents = Counter(lineage(candidate) for candidate in fresh)
    failures = Counter(rule for candidate in evaluated for rule in
                       (final[candidate.id].failed_rules or ()))
    short_circuited = sum(
        1 for candidate in evaluated
        if any(check.get("reason") == "short_circuit"
               for check in (final[candidate.id].checks or {}).values()
               if isinstance(check, dict)))
    timing = reward_timing(lab)
    launch_path = lab.workspace.root / "launch-latest.json"
    launch = json.loads(launch_path.read_text()) if launch_path.is_file() else {}

    return {
        "target": lab.campaign.target,
        "site": lab.campaign.site,
        "campaign": lab.workspace.root.name,
        "candidates": len(candidates),
        "unique_sequences": len({candidate.sequence for candidate in candidates}),
        "evaluated": len(evaluated),
        "evaluation_records": len(evaluations),
        "duplicate_evaluation_requests": len(evaluations) - len({
            (item.experiment_id, item.candidate_id, item.protocol)
            for item in evaluations
        }),
        "pass": len(passed),
        "fresh_pass": len(fresh),
        "fresh_cdr3": len(fresh_cdr3),
        "fresh_pass_rate": round(len(fresh) / len(evaluated), 4) if evaluated else None,
        "pass_rate": round(len(passed) / len(evaluated), 4) if evaluated else None,
        "unique_pass_cdr3": len({cdr3(candidate) for candidate in passed}),
        "unique_fresh_cdr3": len({cdr3(candidate) for candidate in fresh}),
        "diversity_all_pass": {
            "cdr3": pairwise([cdr3(candidate) for candidate in passed]),
            "full": pairwise_full([candidate.sequence for candidate in passed]),
        },
        "diversity_fresh_pass": {
            "cdr3": pairwise([cdr3(candidate) for candidate in fresh]),
            "full": pairwise_full([candidate.sequence for candidate in fresh]),
        },
        "parents": {
            "distinct": len(parents),
            "top": parents.most_common(10),
            "top_share": round(parents.most_common(1)[0][1] / len(fresh), 4)
            if fresh else None,
        },
        "stage1_short_circuit": short_circuited,
        "stage1_survival": round(1 - short_circuited / len(evaluated), 4)
        if evaluated else None,
        "failed_rules": dict(failures.most_common()),
        "pending_evaluations": sum(item.status == "requested"
                                   for item in lab.memory.evaluations.values()),
        "running_tool_runs": sum(item.status == "running"
                                 for item in lab.memory.tool_runs.values()),
        "failed_tool_runs": sum(item.status == "failed"
                                for item in lab.memory.tool_runs.values()),
        "reward": timing,
        "fresh_pass_per_gpu_hour": round(
            len(fresh) / (timing["gpu_seconds"] / 3600), 2)
        if timing["gpu_seconds"] else None,
        "launch_status": launch.get("status"),
        "launch_elapsed_seconds": launch.get("elapsed_seconds"),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    roots = [path.resolve() for path in args.root]
    cache = {}
    rows = [audit(root, history_cache=cache, current_roots=roots) for root in roots]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    print("| target | candidates | evaluated | pass | fresh pass | fresh CDR3 | "
          "unique CDR3 | top parent | CDR3 Hamming | full distance | GPU-h | fresh/GPU-h |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for row in rows:
        cdr3 = row["diversity_fresh_pass"]["cdr3"]
        full = row["diversity_fresh_pass"]["full"]
        top = row["parents"]["top"][0][0] if row["parents"]["top"] else "—"
        print(f"| `{row['target']}` | {row['candidates']} | {row['evaluated']} | "
              f"{row['pass']} | {row['fresh_pass']} | {row['fresh_cdr3']} | "
              f"{row['unique_fresh_cdr3']} | `{top}` | "
              f"{cdr3.get('mean', '—')} / {cdr3.get('median', '—')} | "
              f"{full.get('mean', '—')} / {full.get('median', '—')} | "
              f"{row['reward']['gpu_seconds'] / 3600:.2f} | "
              f"{row['fresh_pass_per_gpu_hour'] or '—'} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
