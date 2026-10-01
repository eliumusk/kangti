"""Read and summarize task evidence; never execute a method or model."""
import json
from pathlib import Path
import time
from kangti.io import read_json, write_json
from kangti.records.inputs import file_hash


def collect_inner_calls(work, *, recorded_calls=None, original_workspace=None, active=False):
    """Read tool evidence locally, including a mirrored run or interrupted call."""
    work = Path(work).resolve()
    original_workspace = Path(original_workspace or work)
    path = work / "tool-events.jsonl"
    calls = []
    entries = list(recorded_calls) if recorded_calls is not None else (
        [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else [])
    recorded = {entry["output"] for entry in entries}
    # A killed process cannot append its final event, but keeps the started call.
    for call in sorted(work.rglob("call.json")):
        entry = read_json(call)
        if entry.get("tool") and entry.get("output") not in recorded:
            entries.append(entry | ({"status": "interrupted"} if not active and entry.get("status") == "running" else {}))
    for entry in entries:
        feedback = {}
        if entry["tool"] == "reward" and entry["status"] == "completed":
            relative = Path(entry["output"]).relative_to(original_workspace)
            output = (work / relative).resolve()
            if not output.is_relative_to(work):
                raise ValueError("Inner tool output left the worker workspace")
            report = read_json(output / "reward-report.json")
            feedback = {"pass_rate": report["pass_rate"], "candidates": report["candidates"],
                        "complete_batch": report["complete_batch"]}
        calls.append(entry | feedback | {"authority": "exploratory_worker_artifact"})
    return calls


def _pointer(path, *, include_hash=True):
    """Return a small, verifiable pointer without copying file contents."""
    path = Path(path)
    result = {"path": str(path)}
    if path.is_file():
        result["bytes"] = path.stat().st_size
        if include_hash:
            result["sha256"] = file_hash(path)
    return result


def _attempt_paths(workspace):
    workspace = Path(workspace).resolve()
    attempt = workspace.parent
    round_dir = attempt.parents[2] if len(attempt.parents) > 2 else attempt.parent
    return workspace, attempt, round_dir, round_dir.parent, attempt.parent


def _compact_pipeline(pipeline):
    if not pipeline:
        return None
    keys = ("name", "version", "method", "change_summary", "parent_sha256", "content_sha256",
            "files", "bundle_path", "entrypoint", "parameters")
    return {key: pipeline[key] for key in keys if key in pipeline}


def method_notes(workspace, limit=12000, *, include_text=True):
    """Return an agent-authored note pointer; text is opt-in for human inspection."""
    if not workspace:
        return None
    path = Path(workspace) / "hypotheses.md"
    if not path.is_file() or path.is_symlink() or path.stat().st_size > 1_000_000:
        return None
    result = {"path": str(path), "sha256": file_hash(path),
              "bytes": path.stat().st_size, "authority": "agent_authored_research_note"}
    if include_text:
        text = path.read_text(errors="replace")
        result.update(text=text[-limit:], truncated=len(text) > limit)
    return result


def summarize_task(status):
    """Create a small task index; detailed evidence remains in the attempt workspace."""
    evaluation = status.get("evaluation", {})
    workspace = status.get("workspace")
    if workspace:
        workspace, attempt, round_dir, run_dir, task_dir = _attempt_paths(workspace)
    else:
        attempt = round_dir = run_dir = task_dir = None
    report = attempt / "evaluation/reward-report.json" if attempt else Path("evaluation/reward-report.json")
    trajectory = attempt / "control/trajectory-manifest.json" if attempt else Path("control/trajectory-manifest.json")
    notes = method_notes(workspace, include_text=False) if workspace else None
    process = status.get("process", {})
    independent = {
        "reward_version": evaluation.get("reward_version"),
        "pass_rate": evaluation.get("pass_rate"),
        "expected_count": evaluation.get("expected_count"),
        "evaluated_count": evaluation.get("evaluated_count"),
        "passed_count": evaluation.get("passed_count"),
        "complete_batch": evaluation.get("complete_batch"),
        "failed_rule_counts": evaluation.get("failed_rule_counts"),
    }
    replay = status.get("pipeline_replay", {})
    return {
        "task_id": status.get("task_id"), "target_id": status.get("target_id"),
        "status": status.get("status"), "direction": status.get("direction"),
        "parent_task_id": status.get("parent_task_id"), "attempt": status.get("attempt"),
        "workspace": str(workspace) if workspace else None,
        "run_dir": str(run_dir) if run_dir else None,
        "round": round_dir.name if round_dir else None,
        "record": _pointer(task_dir / "status.json", include_hash=False) if task_dir else None,
        "error": status.get("error"),
        "pipeline": _compact_pipeline(status.get("pipeline")),
        "pipeline_replay": {key: replay[key] for key in
            ("status", "workspace", "source_sha256", "candidate_sha256", "elapsed_seconds", "network")
            if key in replay} or None,
        "pipeline_unsubmitted": bool(status.get("pipeline_unsubmitted")),
        "independent_evaluation": independent,
        "reward_version": independent["reward_version"],
        "pass_rate": independent["pass_rate"],
        "expected_count": independent["expected_count"],
        "evaluated_count": independent["evaluated_count"],
        "passed_count": independent["passed_count"],
        "failed_rule_counts": independent["failed_rule_counts"],
        "cost": {key: process.get(key) for key in
                  ("elapsed_seconds", "usage_complete", "usage_source")},
        "trajectory": _pointer(trajectory) if trajectory.is_file() else None,
        "research_notes": notes,
        "evidence": {
            "reward_report": _pointer(report) if report.is_file() else None,
            "tool_events": _pointer(workspace / "tool-events.jsonl") if workspace and
                (workspace / "tool-events.jsonl").is_file() else None,
        },
        "evidence_error": status.get("evidence_error"),
        "checkpoint_error": status.get("checkpoint_error"),
    }


def summarize_call(call):
    """Keep measured feedback and artifact pointers without copying full checks."""
    result = {key: call[key] for key in ("tool", "status", "output", "elapsed_seconds", "error", "pass_rate") if key in call}
    result["authority"] = "exploratory_worker_artifact"
    result["candidates"] = [{key: row[key] for key in ("id", "status", "failed_rules", "unavailable_rules") if key in row} |
        {"metrics": {name: check["value"] for name, check in row["checks"].items()} if "checks" in row else row.get("metrics", {})}
        for row in call.get("candidates", [])]
    return result


def task_records(run):
    """Canonical traversal of the durable latest attempt for each task."""
    for path in sorted(Path(run).glob("round-*/tasks/*/status.json")):
        yield path, read_json(path)


def task_rows(run):
    rows = []
    for path, status in task_records(run):
        if status.get("status") == "running" and status.get("attempt"):
            work = path.parent / f"attempt-{status['attempt']:02d}/work"
            status["inner_calls"] = collect_inner_calls(work, original_workspace=status["workspace"], active=True)
        evaluation = status.get("evaluation", {})
        row = {"round": path.parents[2].name, **summarize_task(status),
               "passed_count": evaluation.get("passed_count"),
               "training_eligible": status.get("training_eligible", False),
               "answer": status.get("answer"),
               "inner_calls": [summarize_call(call) for call in status.get("inner_calls", [])],
               "candidate_feedback": evaluation.get("candidates", [])}
        # Human status/report consumers can still inspect the note text; this
        # field is deliberately absent from the planner/worker summary above.
        row["research_notes"] = method_notes(status.get("workspace"))
        rows.append(row)
    return rows


def read_status(run):
    run = Path(run)
    state = read_json(run / "state.json")
    if state.get("status") == "running" and state.get("deadline_unix"):
        total = read_json(run / "config.json")["budget_seconds"]
        state["remaining_seconds"] = max(0, round(state["deadline_unix"] - time.time(), 3))
        state["elapsed_seconds"] = round(total - state["remaining_seconds"], 3)
    rows = task_rows(run)
    return {"state": state, "results": rows, "counts": {
        "tasks": len(rows), "methods_delivered": sum(bool(r.get("pipeline")) for r in rows),
        "independently_evaluated": sum(r.get("pass_rate") is not None for r in rows),
        "passed_candidates": sum(r.get("passed_count") or 0 for r in rows)}}


def write_report(run, cfg, reward):
    run = Path(run)
    rows = task_rows(run)
    write_json(run / "results.json", rows)
    lines = [f"# {cfg['name']}", "", f"Reward: {reward['version']}", "",
             "Method delivery, computational passage and experimental outcome are separate.", "",
             "| Round | Task | State | Pass / expected | Rate |", "|---|---|---|---|---|"]
    for r in rows:
        rate = "pending" if r["pass_rate"] is None else f"{r['pass_rate']:.1%}"
        lines.append(f"| {r['round']} | {r['task_id']} | {r['status']} | {r['passed_count']} / {r['expected_count']} | {rate} |")
    (run / "report.md").write_text("\n".join(lines) + "\n")
    write_run_index(run)


def _relative(run, path):
    path = Path(path)
    try:
        return str(path.resolve().relative_to(run.resolve()))
    except ValueError:
        return str(path)


def write_run_index(run):
    """Write a shallow, idempotent human entry point to the original evidence."""
    run = Path(run).resolve()
    planners = []
    for process in sorted(run.glob("round-*/planner/attempt-*/control/process.json")):
        attempt = process.parents[1]
        manifest = attempt / "control/trajectory-manifest.json"
        planners.append({"round": attempt.parents[1].name, "attempt": attempt.name,
            "workspace": _relative(run, attempt / "work"),
            "stdin": _relative(run, attempt / "control/stdin.txt"),
            "process": _relative(run, process),
            "plan": _relative(run, attempt.parents[1] / "plan.json")
                if (attempt.parents[1] / "plan.json").exists() else None,
            "trajectory": _relative(run, manifest) if manifest.exists() else None,
            "raw_rollouts": _relative(run, attempt / "control/codex-sessions")})
    tasks = []
    for status_path in sorted(run.glob("round-*/tasks/*/status.json")):
        status = read_json(status_path)
        latest_attempt = status_path.parent / f"attempt-{status.get('attempt', 1):02d}"
        attempt_rows = []
        for attempt in sorted(status_path.parent.glob("attempt-*")):
            if not attempt.is_dir():
                continue
            process = attempt / "control/process.json"
            report = attempt / "evaluation/reward-report.json"
            candidate = attempt / "evaluation/candidates.json"
            if not candidate.exists():
                candidate = attempt / "pipeline-execution/work/candidates.json"
            trajectory = attempt / "control/trajectory-manifest.json"
            attempt_rows.append({"attempt": attempt.name, "latest": attempt == latest_attempt,
                "workspace": _relative(run, attempt / "work"),
                "process": _relative(run, process) if process.exists() else None,
                "process_status": read_json(process).get("status") if process.exists() else None,
                "candidate": _relative(run, candidate) if candidate.exists() else None,
                "reward_report": _relative(run, report) if report.exists() else None,
                "trajectory": _relative(run, trajectory) if trajectory.exists() else None,
                "raw_rollouts": _relative(run, attempt / "control/codex-sessions")})
        attempt = latest_attempt
        evaluation = status.get("evaluation", {})
        report = attempt / "evaluation/reward-report.json"
        candidate = attempt / "evaluation/candidates.json"
        if not candidate.exists():
            candidate = attempt / "pipeline-execution/work/candidates.json"
        trajectory = attempt / "control/trajectory-manifest.json"
        tasks.append({"round": status_path.parents[2].name, "task_id": status.get("task_id"),
            "status": status.get("status"), "workspace": _relative(run, status.get("workspace", attempt / "work")),
            "record": _relative(run, status_path), "pipeline": _relative(run, attempt / "pipeline-bundle")
                if (attempt / "pipeline-bundle").exists() else None,
            "reward_report": _relative(run, report) if report.exists() else None,
            "candidate": _relative(run, candidate) if candidate.exists() else None,
            "pass_rate": evaluation.get("pass_rate"), "complete_batch": evaluation.get("complete_batch"),
            "trajectory": _relative(run, trajectory) if trajectory.exists() else None,
            "raw_rollouts": _relative(run, attempt / "control/codex-sessions"),
            "attempts": attempt_rows})
    retrieved = [_relative(run, path) for path in sorted(run.glob("round-*/retrieved-experiences.json"))]
    index = {"format_version": 1, "run": str(run),
        "state": _relative(run, run / "state.json"), "report": _relative(run, run / "report.md"),
        "results": _relative(run, run / "results.json"), "retrieved_experiences": retrieved,
        "planners": planners, "tasks": tasks,
        "raw_evidence_note": "stdin.txt is host-generated input; trajectory points to the native rollout manifest; raw_rollouts points to preserved Codex files. Every task attempt is listed; latest marks the attempt referenced by status.json."}
    write_json(run / "run-index.json", index)
    lines = [f"# Run index: {run.name}", "", "This shallow index links to original evidence; it does not copy rollout or tool output.", "",
             f"- State: [`state.json`](state.json)", f"- Report: [`report.md`](report.md)",
             f"- Results: [`results.json`](results.json)", "", "## Planner sessions", ""]
    if planners:
        for row in planners:
            links = [f"[`work`]({row['workspace']})", f"[`stdin.txt`]({row['stdin']})",
                     f"[`process.json`]({row['process']})", f"[`raw codex sessions`]({row['raw_rollouts']})"]
            if row["plan"]:
                links.insert(1, f"[`plan.json`]({row['plan']})")
            if row["trajectory"]:
                links.insert(3, f"[`trajectory manifest`]({row['trajectory']})")
            lines.append(f"- {row['round']} / {row['attempt']}: " + ", ".join(links))
    else:
        lines.append("- None recorded yet.")
    lines += ["", "## Task workspaces and scoring", ""]
    if tasks:
        lines += ["| Round | Task | Attempt | State | Pass rate | Workspace | Candidate | Reward report | Trajectory |", "|---|---|---:|---|---:|---|---|---|---|"]
        for row in tasks:
            rate = "pending" if row["pass_rate"] is None else f"{row['pass_rate']:.1%}"
            reward_link = f"[`report`]({row['reward_report']})" if row["reward_report"] else "—"
            candidate_link = f"[`candidate`]({row['candidate']})" if row["candidate"] else "—"
            trajectory_link = f"[`manifest`]({row['trajectory']})" if row["trajectory"] else "—"
            for attempt_row in row["attempts"]:
                marker = " latest" if attempt_row["latest"] else " preserved"
                attempt_candidate = f"[`candidate`]({attempt_row['candidate']})" if attempt_row["candidate"] else "—"
                attempt_reward = f"[`report`]({attempt_row['reward_report']})" if attempt_row["reward_report"] else "—"
                attempt_trajectory = f"[`manifest`]({attempt_row['trajectory']})" if attempt_row["trajectory"] else "—"
                lines.append(f"| {row['round']} | {row['task_id']} | {attempt_row['attempt']}{marker} | {row['status'] if attempt_row['latest'] else attempt_row['process_status'] or 'preserved'} | {rate if attempt_row['latest'] else '—'} | [`workspace`]({attempt_row['workspace']}) | {attempt_candidate} | {attempt_reward} | {attempt_trajectory} |")
    else:
        lines.append("- None recorded yet.")
    lines += ["", "## Cross-run experience indexes", ""]
    lines += [f"- [`{path}`]({path})" for path in retrieved] or ["- None recorded yet."]
    (run / "index.md").write_text("\n".join(lines) + "\n")
