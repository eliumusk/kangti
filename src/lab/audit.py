"""Read-only audit and peers projections over lab campaigns.

The wrap-up table and the decision-time view are the same numbers read at
different moments, so there is one projection, never a second fact source.

Measurement conventions follow `tasks/tools/lab_campaign_audit.py` (the
five-target report's tooling): final evaluation per candidate, exact-sequence
and CDR3 freshness against historical runs, parent concentration from lineage.
CDR3 freshness is only defined for candidates that share the reference binder's
length; a different scaffold is reported as not evaluable instead of being
sliced with the seed's indices.
On top of that this module adds what the agent needs while deciding:

- effective independent solution counts: participation ratio over a
  similarity kernel, so diversity does not depend on a cluster cutoff;
- polish: how much selection pressure stands behind each pass (lineage
  depth and evaluated ancestors), separating one-shot evidence from
  threshold grinding;
- flat tool names: historical `builtin-science:<action>` tool runs are
  reported under their action name.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime
import itertools
import json
from pathlib import Path
import statistics
import subprocess

from settings import ROOT

from .lab import Lab

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"
SEQUENCE_TEXT_GLOBS = ("*.json", "*.jsonl", "*.txt", "*.log", "*.md", "*.csv",
                      "*.fa", "*.fasta", "*.yaml", "*.yml", "*.out")


def _hamming(left, right):
    return sum(a != b for a, b in zip(left, right))


def _edit_distance(left, right):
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


def _distance(left, right):
    if len(left) == len(right):
        return _hamming(left, right)
    return _edit_distance(left, right)


def _distance_summary(values):
    values = list(values)
    if len(values) < 2:
        return {"items": len(values), "unique_items": len(set(values))}
    distances = [_distance(left, right) for left, right in itertools.combinations(values, 2)]
    return {"items": len(values), "unique_items": len(set(values)),
            "pairs": len(distances), "mean": round(statistics.mean(distances), 2),
            "median": statistics.median(distances),
            "min": min(distances), "max": max(distances)}


def _participation_ratio(values):
    """Effective number of independent items under a distance kernel.

    PR = (tr S)^2 / tr(S^2) over the similarity matrix S_ij = 1 - d_ij / maxlen
    (clamped at zero). The diagonal is 1, so tr S = N; identical items collapse
    the ratio to 1 and mutually far items raise it to N. No cutoff is drawn.
    """
    values = list(values)
    if not values:
        return {"items": 0, "effective": 0.0}
    if len(values) == 1:
        return {"items": 1, "effective": 1.0}
    squared = 0.0
    for left, right in itertools.product(values, values):
        length = max(len(left), len(right)) or 1
        similarity = max(0.0, 1.0 - _distance(left, right) / length)
        squared += similarity * similarity
    effective = (len(values) ** 2 / squared) if squared else float(len(values))
    return {"items": len(values), "effective": round(effective, 2)}


def _target_spec(lab: Lab) -> dict:
    path = ROOT / "targets" / lab.campaign.target / "target.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    selected = next((item for item in spec["targets"]
                     if item["id"] == lab.campaign.site), None)
    if selected is None:
        raise ValueError(f"unknown site {lab.campaign.site}")
    return selected


def _flat_tool_name(tool: str, action: str) -> str:
    """Old bundled pseudo-tool names map onto their flat action names."""
    if tool == "builtin-science":
        return action
    return tool


def _final_evaluation(lab: Lab, candidate_id: str):
    completed = [item for item in lab.memory.evaluations_for(candidate_id=candidate_id)
                 if item.status == "completed"]
    if not completed:
        return None
    return max(completed, key=lambda item: (item.completed_at or "", item.id))


def _lineage_key(candidate):
    if candidate.parent_ids:
        return candidate.parent_ids[0]
    for source in (candidate.origin, candidate.metadata):
        for key in ("parent_id", "parent", "source_candidate", "parent_family",
                    "pose", "design_backbone"):
            value = source.get(key)
            if isinstance(value, str) and value:
                return value
    return "unknown"


def _lineage_depth(lab: Lab, candidate) -> tuple[int, int]:
    """Return (chain length, evaluated ancestors) behind this candidate."""
    depth = 0
    evaluated = 0
    current = candidate
    seen = {candidate.id}
    while current.parent_ids:
        parent_id = current.parent_ids[0]
        if parent_id in seen or parent_id not in lab.memory.candidates:
            break
        seen.add(parent_id)
        current = lab.memory.candidates[parent_id]
        depth += 1
        if _final_evaluation(lab, current.id) is not None:
            evaluated += 1
    return depth, evaluated


def _reward_timing(lab: Lab) -> dict:
    calls = []
    for path in (lab.workspace.root / "artifacts" / "reward-runs").glob("**/call.json"):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        process = record.get("process") or {}
        elapsed = process.get("elapsed_seconds")
        if isinstance(elapsed, (int, float)):
            calls.append({"path": path.relative_to(lab.workspace.root).as_posix(),
                          "elapsed_seconds": elapsed, "status": process.get("status")})
    gpu_seconds = sum(item["elapsed_seconds"] for item in calls
                      if item["status"] == "completed")
    return {"completed_calls": sum(item["status"] == "completed" for item in calls),
            "failed_calls": sum(item["status"] == "failed" for item in calls),
            "gpu_seconds": round(gpu_seconds, 1)}


def _historical_dirs(target: str, history_roots, current_roots) -> list[Path]:
    current = {path.resolve() for path in current_roots}
    found = []
    for history_root in history_roots:
        if not history_root.is_dir():
            continue
        found.extend(path for path in history_root.iterdir()
                     if path.is_dir() and path.name != "archive"
                     and target in path.name and path.resolve() not in current)
        archive = history_root / "archive"
        if archive.is_dir():
            for bucket in archive.iterdir():
                if not bucket.is_dir() or bucket.name == "studies":
                    continue
                found.extend(path for path in bucket.iterdir()
                             if path.is_dir() and path.name[:8].isdigit()
                             and path.name[8:9] == "-" and target in path.name
                             and path.resolve() not in current)
    return sorted(set(found))


def _scan_history(target: str, length: int, history_roots, current_roots) -> set[str]:
    directories = _historical_dirs(target, history_roots, current_roots)
    if not directories:
        return set()
    pattern = f"[{AMINO_ACIDS}]{{{length}}}"
    text_globs = [f"--glob={item}" for item in SEQUENCE_TEXT_GLOBS]
    command = ["rg", "-o", "--no-filename", "--no-messages", "--max-filesize", "20M",
               *text_globs, pattern, *[str(path) for path in directories]]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    except FileNotFoundError as exc:
        raise RuntimeError("ripgrep (rg) is required to scan historical sequences") from exc
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr.strip() or "historical sequence scan failed")
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


def audit(root: Path, *, history_roots=None, history=None, current_roots=()) -> dict:
    """Project one campaign into the audit row; never writes anything."""
    lab = Lab.open(root)
    history_roots = [Path(item) for item in (history_roots or [ROOT / "runs"])]
    spec = _target_spec(lab)
    binder_length = len(spec["seed_binder_sequence"])
    cdr3_positions = spec.get("cdr3_positions") or []

    if history is None:
        history = _scan_history(lab.campaign.target, binder_length,
                                history_roots, current_roots)
    history_cdr3 = {sequence[cdr3_positions[0] - 1:cdr3_positions[-1]]
                    for sequence in history
                    if len(sequence) == binder_length and cdr3_positions}

    candidates = list(lab.memory.candidates.values())
    evaluations = list(lab.memory.evaluations.values())
    final = {candidate.id: _final_evaluation(lab, candidate.id) for candidate in candidates}
    evaluated = [candidate for candidate in candidates if final[candidate.id] is not None]
    passed = [candidate for candidate in evaluated
              if final[candidate.id].verdict == "pass"]
    fresh = [candidate for candidate in passed if candidate.sequence not in history]

    def cdr3(candidate):
        """Seed-relative CDR3 slice, or None when it is not defined.

        The stored positions are indices into the reference binder. A design
        of another length (a different scaffold, an insertion) cannot be
        sliced with them without renumbering, so the projection says "not
        evaluable" instead of cutting an arbitrary window. The reward numbers
        every candidate itself with ANARCI; this read-only audit does not,
        so it must not pretend the seed window applies.
        """
        if not cdr3_positions or len(candidate.sequence) != binder_length:
            return None
        return candidate.sequence[cdr3_positions[0] - 1:cdr3_positions[-1]]

    evaluable_pass = [candidate for candidate in passed if cdr3(candidate) is not None]
    evaluable_fresh = [candidate for candidate in fresh if cdr3(candidate) is not None]
    fresh_cdr3 = [candidate for candidate in evaluable_fresh
                  if cdr3(candidate) not in history_cdr3]

    parents = Counter(_lineage_key(candidate) for candidate in fresh)
    failures = Counter(rule for candidate in evaluated for rule in
                       (final[candidate.id].failed_rules or ()))
    short_circuited = sum(
        1 for candidate in evaluated
        if any(check.get("reason") == "short_circuit"
               for check in (final[candidate.id].checks or {}).values()
               if isinstance(check, dict)))

    depths = []
    evaluated_ancestors = []
    for candidate in passed:
        depth, ancestors = _lineage_depth(lab, candidate)
        depths.append(depth)
        evaluated_ancestors.append(ancestors)
    polish = {
        "passes": len(passed),
        "lineage_depth_mean": round(statistics.mean(depths), 2) if depths else None,
        "lineage_depth_median": statistics.median(depths) if depths else None,
        "lineage_depth_max": max(depths) if depths else None,
        "heavily_polished": sum(1 for depth in depths if depth >= 3),
        "first_shot": sum(1 for depth in depths if depth == 0),
        "one_shot_share": round(sum(1 for depth in depths if depth == 0) / len(passed), 4)
        if passed else None,
        "evaluated_ancestor_mean": round(statistics.mean(evaluated_ancestors), 2)
        if evaluated_ancestors else None,
    }

    tools = Counter(_flat_tool_name(run.tool, run.action)
                    for run in lab.memory.tool_runs.values())
    attribution = [{
        "candidate": candidate.id,
        "experiment": sorted(lab.memory.candidate_experiments.get(candidate.id, ()))[0]
                      or None,
        "origin_tool": (candidate.origin or {}).get("tool")
                       or (candidate.metadata or {}).get("design_tool"),
        "parent_count": len(candidate.parent_ids),
    } for candidate in passed]
    timing = _reward_timing(lab)
    launch_path = lab.workspace.root / "launch-latest.json"
    launch = json.loads(launch_path.read_text(encoding="utf-8")) \
        if launch_path.is_file() else {}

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
            for item in evaluations}),
        "pass": len(passed),
        "fresh_pass": len(fresh),
        "fresh_cdr3": len(fresh_cdr3),
        "fresh_cdr3_unevaluable": len(fresh) - len(evaluable_fresh),
        "cdr3_evaluable": {
            "pass": len(evaluable_pass), "pass_total": len(passed),
            "fresh": len(evaluable_fresh), "fresh_total": len(fresh),
        },
        "pass_rate": round(len(passed) / len(evaluated), 4) if evaluated else None,
        "fresh_pass_rate": round(len(fresh) / len(evaluated), 4) if evaluated else None,
        "unique_pass_cdr3": len({cdr3(candidate) for candidate in evaluable_pass}),
        "unique_fresh_cdr3": len({cdr3(candidate) for candidate in evaluable_fresh}),
        "unique_pass_sequences": len({candidate.sequence for candidate in passed}),
        "diversity_fresh_pass": {
            "cdr3": _distance_summary([cdr3(candidate) for candidate in evaluable_fresh]),
            "full": _distance_summary([candidate.sequence for candidate in fresh]),
        },
        "effective_independent": {
            "pass_cdr3": _participation_ratio([cdr3(c) for c in evaluable_pass]),
            "pass_full": _participation_ratio([c.sequence for c in passed]),
            "fresh_cdr3": _participation_ratio([cdr3(c) for c in evaluable_fresh]),
        },
        "polish": polish,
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
        "tool_runs_by_name": dict(tools.most_common()),
        "pass_attribution": attribution,
        "reward": timing,
        "fresh_pass_per_gpu_hour": round(
            len(fresh) / (timing["gpu_seconds"] / 3600), 2)
        if timing["gpu_seconds"] else None,
        "launch_status": launch.get("status"),
        "launch_elapsed_seconds": launch.get("elapsed_seconds"),
    }


def portfolio(roots, *, history_roots=None, history=None) -> dict:
    """Read-only aggregate over a flock: N independent journals, usually one target.

    The per-campaign audit answers "what did this agent produce". A flock also
    needs the portfolio questions: how much unique value the whole group
    produced, how much of it is the same sequence found twice (shared basins),
    and whether the effort is spread over agents or concentrated in one. This
    projection never writes and never assigns work.
    """
    roots = [Path(root) for root in roots]
    if not roots:
        raise ValueError("portfolio needs at least one campaign root")
    rows = [audit(root, history_roots=history_roots, history=history,
                  current_roots=roots) for root in roots]

    per_agent_sequences, per_agent_cdr3 = [], []
    for root in roots:
        lab = Lab.open(root)
        spec = _target_spec(lab)
        positions = spec.get("cdr3_positions") or []
        binder_length = len(spec["seed_binder_sequence"])
        final = {candidate.id: _final_evaluation(lab, candidate.id)
                 for candidate in lab.memory.candidates.values()}
        sequences = [candidate.sequence for candidate in lab.memory.candidates.values()
                     if final[candidate.id] is not None
                     and final[candidate.id].verdict == "pass"]
        per_agent_sequences.append(sequences)
        # The seed-relative window is defined only for same-length candidates;
        # cross-scaffold passes are reported as not evaluable, never sliced
        # with arbitrary indices (same convention as audit.fresh_cdr3).
        per_agent_cdr3.append([
            sequence[positions[0] - 1:positions[-1]] for sequence in sequences
            if positions and len(sequence) == binder_length])

    sequences = [set(group) for group in per_agent_sequences]
    all_passes = [sequence for group in per_agent_sequences for sequence in group]
    unique = sorted(set(all_passes))
    shared = {sequence for sequence in unique
              if sum(sequence in group for group in sequences) > 1}
    cdr3_groups = [set(group) for group in per_agent_cdr3]
    all_cdr3 = [item for group in per_agent_cdr3 for item in group]
    unique_cdr3 = sorted(set(all_cdr3))
    cdr3_shared = {item for item in unique_cdr3
                   if sum(item in group for group in cdr3_groups) > 1}
    gpu_hours = sum((row["reward"]["gpu_seconds"] or 0) for row in rows) / 3600

    return {
        "agents": len(rows),
        "totals": {
            "evaluated": sum(row["evaluated"] for row in rows),
            "pass_records": len(all_passes),
            "fresh_pass": sum(row["fresh_pass"] for row in rows),
            "unique_pass_sequences": len(unique),
            "gpu_hours": round(gpu_hours, 2),
            "effective_independent": _participation_ratio(unique),
            "effective_independent_cdr3": _participation_ratio(unique_cdr3),
            "cdr3_evaluable_pass": len(all_cdr3),
            "cdr3_unevaluable_pass": len(all_passes) - len(all_cdr3),
        },
        "coverage": {
            "passing_agents": sum(1 for group in sequences if group),
            "share": round(sum(1 for group in sequences if group) / len(rows), 4),
        },
        "cross_agent": {
            "shared_sequences": len(shared),
            "shared_share": round(len(shared) / len(unique), 4) if unique else 0.0,
            "unique_to_one_agent": len(unique) - len(shared),
            "cdr3_shared_sequences": len(cdr3_shared),
        },
        "per_agent": [{
            "campaign": row["campaign"],
            "target": row["target"],
            "evaluated": row["evaluated"],
            "pass": row["pass"],
            "fresh_pass": row["fresh_pass"],
            "unique_pass_sequences": row["unique_pass_sequences"],
            "effective_pass_cdr3": row["effective_independent"]["pass_cdr3"]["effective"],
            "gpu_hours": round((row["reward"]["gpu_seconds"] or 0) / 3600, 2),
            "launch_status": row["launch_status"],
        } for row in rows],
    }


def peers(roots) -> list[dict]:
    """Cross-campaign claims and conclusions: who is testing what, and what died.

    The claim is the experiment hypothesis; the coordination surface stays a
    read-only projection over journals. Nothing here writes or assigns.
    """
    rows = []
    for root in roots:
        lab = Lab.open(root)
        campaigns_peers = {
            "campaign": lab.workspace.root.name,
            "target": lab.campaign.target,
            "site": lab.campaign.site,
            "experiments": [],
        }
        for experiment in lab.memory.experiments_for():
            candidate_ids = [cid for cid, ids
                             in lab.memory.candidate_experiments.items()
                             if experiment.id in ids]
            passes = sum(
                1 for cid in candidate_ids
                for evaluation in lab.memory.evaluations_for(
                    experiment_id=experiment.id, candidate_id=cid)
                if evaluation.status == "completed" and evaluation.verdict == "pass")
            campaigns_peers["experiments"].append({
                "id": experiment.id,
                "hypothesis": experiment.hypothesis,
                "status": experiment.status,
                "tags": list(experiment.tags),
                "created_at": experiment.created_at,
                "closed_at": experiment.closed_at,
                "conclusion": experiment.conclusion,
                "candidates": len(candidate_ids),
                "passes": passes,
            })
        rows.append(campaigns_peers)
    return rows
