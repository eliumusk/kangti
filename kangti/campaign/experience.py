"""Version-scoped persistent experience retrieval; no task execution."""
from pathlib import Path
from kangti.io import digest, now, read_json, write_json
from kangti.records.inputs import file_hash
from kangti.records.evidence import method_notes


def remember(root, run_dir, round_name, status, reward_hash, summary):
    identity = digest([str(run_dir), round_name, status["task_id"], status["attempt"]])
    destination = Path(root) / "shared/experience" / (identity + ".json")
    if destination.exists():
        return identity
    workspace = Path(status["workspace"])
    trajectory = workspace.parent / "control/trajectory-manifest.json"
    report = workspace.parent / "evaluation/reward-report.json"
    artifacts = {str(p): file_hash(p) for p in (trajectory, report) if p.is_file()}
    for call in status.get("inner_calls", []):
        output = Path(call["output"]).resolve()
        if not output.is_relative_to(workspace.resolve()):
            raise ValueError("Experience tool evidence leaves workspace")
        for name in ("call.json", "reward-report.json"):
            evidence = output / name
            if evidence.is_file():
                artifacts[str(evidence)] = file_hash(evidence)
    notes = method_notes(workspace, include_text=False)
    if notes:
        artifacts[notes["path"]] = notes["sha256"]
    entry = {"id": identity, "created_at": now(), "run_dir": str(run_dir), "round": round_name,
             "reward_sha256": reward_hash, "target_id": status["target_id"],
             "evidence_sha256": artifacts, "trajectory": str(trajectory) if trajectory.exists() else None,
             "method_claims_are_agent_authored": True, "final_metrics_are_host_recomputed": bool(report.exists()),
             **summary, "research_notes": notes}
    write_json(destination, entry)
    return identity


def _compact_entry(entry):
    """Strip legacy copied evidence from the planner/worker view."""
    keys = ("id", "created_at", "run_dir", "round", "reward_sha256", "target_id", "status", "direction",
            "task_id", "parent_task_id", "attempt", "workspace", "record", "error", "pipeline",
            "pipeline_replay", "pipeline_unsubmitted", "trajectory", "evidence",
            "method_claims_are_agent_authored", "final_metrics_are_host_recomputed", "reward_version",
            "pass_rate", "expected_count", "evaluated_count", "passed_count", "failed_rule_counts", "cost")
    value = {key: entry[key] for key in keys if key in entry}
    evaluation = entry.get("independent_evaluation")
    if evaluation:
        value["independent_evaluation"] = evaluation
    else:
        value["independent_evaluation"] = {
            key: entry.get(key) for key in
            ("reward_version", "pass_rate", "expected_count", "evaluated_count", "passed_count",
             "complete_batch", "failed_rule_counts") if key in entry}
    notes = entry.get("research_notes")
    if notes:
        value["research_notes"] = {key: notes[key] for key in
            ("path", "sha256", "bytes", "authority", "truncated") if key in notes}
    return value


def _failed_rule_count(entry):
    counts = entry.get("failed_rule_counts") or entry.get("independent_evaluation", {}).get("failed_rule_counts")
    if isinstance(counts, dict):
        return sum(int(v) for v in counts.values() if isinstance(v, int))
    return sum(len(row.get("failed_rules", [])) for row in entry.get("candidate_feedback", []))


def retrieve(root, target_ids, reward_hash, limit=6, exclude_run=None):
    eligible = []
    for path in (Path(root) / "shared/experience").glob("*.json"):
        entry = read_json(path)
        if entry["target_id"] not in target_ids or entry["reward_sha256"] != reward_hash:
            continue
        if exclude_run and entry["run_dir"] == str(exclude_run):
            continue
        if any(not Path(p).is_file() or file_hash(Path(p)) != sha for p, sha in entry["evidence_sha256"].items()):
            continue
        pipeline = entry.get("pipeline")
        if pipeline and any(not (Path(pipeline["bundle_path"]) / p).is_file() or
                            file_hash(Path(pipeline["bundle_path"]) / p) != sha for p, sha in pipeline["files"].items()):
            continue
        eligible.append(_compact_entry(entry) | {"experience_record": str(path.resolve()),
            "experience_record_sha256": file_hash(path)})
    # Include both strong outcomes and recent failures. Failed gates are a search
    # diagnostic, never a replacement for the all-gates Reward.
    recent = sorted(eligible, key=lambda e: e["created_at"], reverse=True)
    ranked = sorted(recent, key=lambda e: (e.get("pass_rate") or 0, -_failed_rule_count(e)), reverse=True)
    chosen = {e["id"]: e for e in ranked[:max(1, limit // 2)]}
    for entry in recent:
        if len(chosen) >= limit:
            break
        chosen.setdefault(entry["id"], entry)
    return list(chosen.values())
