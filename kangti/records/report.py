"""Audit a real run's native trajectories, inner calls and independent results."""
import argparse
from collections import Counter
from pathlib import Path

from kangti.records.inputs import file_hash
from kangti.io import digest, read_json, write_json, now
from kangti.records.trajectories import process_cost, native_thread_id
from kangti.records.evidence import collect_inner_calls, task_records


def inner_rewards(status, attempt):
    """Recover finished calls even when the worker never returned a final answer."""
    active = status.get("status") == "running"
    calls = collect_inner_calls(attempt / "work", recorded_calls=None if active else status.get("inner_calls"),
                                original_workspace=status["workspace"], active=active)
    return [call for call in calls if call["tool"] == "reward" and
            call["status"] == "completed" and call.get("complete_batch")]


def report(run, output=None):
    output = output or run
    output.mkdir(parents=True, exist_ok=True)
    code = read_json(run / "code-manifest.json")
    code_intact = all((run / "code-snapshot" / name).is_file() and
                      file_hash(run / "code-snapshot" / name) == sha for name, sha in code["files"].items())
    expected_sessions = {str(p.parent.relative_to(run)): read_json(p).get("thread_id")
        for p in sorted(run.glob("round-*/**/control/process.json"))
        if read_json(p).get("role") in ("planner", "worker")}
    usage = Counter()
    costs = {control: process_cost(run / control / "process.json") for control in expected_sessions}
    for control in expected_sessions:
        usage.update(costs[control]["usage"])
    sessions, indexed_native_files = [], set()
    for path in sorted(run.glob("round-*/**/control/trajectory-manifest.json")):
        manifest = read_json(path)
        indexed_native_files.update(str((path.parent / f["path"]).relative_to(run)) for f in manifest["files"]
                                    if native_thread_id(path.parent / f["path"]) == manifest["thread_id"])
        intact = manifest["status"] == "captured" and all(
            file_hash(path.parent / f["path"]) == f["sha256"] for f in manifest["files"])
        intact &= file_hash(path.parent / manifest["conversation_file"]) == manifest["conversation_sha256"]
        sessions.append({"manifest": str(path.relative_to(run)), "thread_id": manifest["thread_id"],
                         "intact": intact, "roles": manifest["roles"], "compactions": manifest["compaction_events"]})
    unindexed_native = {str(p.relative_to(run)): file_hash(p)
        for p in run.glob("round-*/**/control/codex-sessions/**/rollout-*.jsonl")
        if str(p.relative_to(run)) not in indexed_native_files}
    tasks = []
    for path, status in task_records(run):
        final = status.get("evaluation", {})
        replay = status.get("pipeline_replay", {})
        attempt = path.parent / f"attempt-{status['attempt']:02d}"
        inner = inner_rewards(status, attempt)
        bundle = status.get("pipeline")
        bundle_intact = bool(bundle) and all((attempt / "pipeline-bundle" / name).is_file() and
            file_hash(attempt / "pipeline-bundle" / name) == sha for name, sha in bundle["files"].items())
        replay_candidates = attempt / "pipeline-execution/work/candidates.json"
        evaluated_candidates = attempt / "evaluation/candidates.json"
        replay_scored = replay_candidates.is_file() and evaluated_candidates.is_file() and (
            digest(read_json(replay_candidates)) == digest(read_json(evaluated_candidates)) ==
            replay.get("candidate_sha256") == status.get("candidate_sha256"))
        tasks.append({"round": path.parents[2].name, "task": status["task_id"], "status": status["status"],
            "submitted_workflow": status.get("answer", {}).get("status") == "completed" or
                                  status.get("submission_from_blocked_worker", False),
            "parent": status["parent_task_id"], "direction": status["direction"],
            "inner_reward_calls": len(inner), "inner_results": [{"output": c["output"],
                "elapsed_seconds": c["elapsed_seconds"], "candidate_results": [{"id": x["id"],
                    "failed_rules": x["failed_rules"], "unavailable_rules": x["unavailable_rules"]} for x in c["candidates"]]} for c in inner],
            "replayed": replay.get("status") == "replayed", "replay_network": replay.get("network"),
            "workflow_bundle_intact": bundle_intact, "replayed_candidates_independently_scored": replay_scored,
            "complete_batch": final.get("complete_batch"), "pass_rate": final.get("pass_rate"),
            "final_failed_rules": [r["failed_rules"] for r in final.get("candidates", [])],
            "pipeline": status.get("pipeline"), "experience_id": status.get("experience_id"),
            "process_cost": costs.get(str((attempt / "control").relative_to(run))),
            "error": status.get("error")})
    plans = [{"round": p.parent.name, **read_json(p)} for p in sorted(run.glob("round-*/plan.json"))]
    retrieved = {p.parent.name: [e["id"] for e in read_json(p)] for p in sorted(run.glob("round-*/retrieved-experiences.json"))}
    complete = [t for t in tasks if t["status"] == "evaluated"]
    submitted = [t for t in tasks if t["submitted_workflow"]]
    value = {"run": str(Path("runs") / run.name), "state": read_json(run / "state.json"),
        "code_commit": code["commit"], "expected_native_sessions": expected_sessions,
        "audit_script_sha256": file_hash(Path(__file__)), "agent_token_usage": dict(usage),
        "agent_token_usage_complete": bool(costs) and not unindexed_native and all(c["usage_complete"] for c in costs.values()),
        "unindexed_native_files": unindexed_native,
        "session_costs": costs,
        "completed_inner_reward_calls": sum(t["inner_reward_calls"] for t in tasks),
        "sessions": sessions, "tasks": tasks, "plans": plans, "retrieved_experience_ids": retrieved,
        "checks": {"code_snapshot_intact": code_intact,
            "native_sessions_intact": bool(sessions) and not unindexed_native and all(s["intact"] for s in sessions) and
                {str(Path(s["manifest"]).parent): s["thread_id"] for s in sessions} == expected_sessions,
            "multiple_inner_reward_calls_observed": any(t["inner_reward_calls"] >= 2 for t in tasks),
            "outer_replanning_observed": len(plans) >= 2,
            "all_submitted_workflows_replayed_and_scored": bool(submitted) and all(
                t["replayed"] and t["complete_batch"] and t["workflow_bundle_intact"] and
                t["replayed_candidates_independently_scored"] for t in submitted),
            "cross_run_retrieval_observed": any(retrieved.values())},
        "passed_final_candidates": sum(t["pass_rate"] == 1 for t in complete),
        "evaluated_final_candidates": len(complete),
        "scope": "Observed engineering evidence. Multiple calls alone do not prove a useful strategy change or biological efficacy."}
    write_json(output / "acceptance.json", value)
    lines = ["# 自主探索实际运行", "", f"代码：`{value['code_commit']}`。状态：`{value['state']['status']}`。",
        f"原生会话 {len(sessions)} 个；最终独立评测 {len(complete)} 个候选，通过 {value['passed_final_candidates']} 个。", "",
        "| 轮次 | 子任务 | 内部完整 Reward 次数 | 源码重跑 | 外部复核 |", "|---|---|---:|---|---|"]
    for t in tasks:
        lines.append(f"| {t['round']} | {t['task']} | {t['inner_reward_calls']} | {t['replayed']} | {t['pass_rate'] if t['complete_batch'] else t['status']} |")
    lines += ["", "检查记录："] + [f"- {k}: {v}" for k, v in value["checks"].items()]
    if not value["agent_token_usage_complete"]:
        lines += ["", "成本包含中断会话的最后原生累计计数，仅为已记录下限；没有最终计数的会话不能按零成本处理。"]
    lines += ["", "检查仅覆盖本次运行；首次运行没有历史经验时 cross_run_retrieval_observed 为 false，另行进行的跨运行探测须查其独立报告。",
        "逐项失败、计划理由、成本、流程哈希及轨迹索引见同目录 acceptance.json。调用次数证明发生了实算，策略是否合理须结合实际会话和研究摘要判断。全计算门槛通过也不等于湿实验有效。", ""]
    (output / "acceptance.md").write_text("\n".join(lines))
    return value


def compare_cohort(directory):
    """Compare antigen/site outcomes without counting repeated sequences as hits."""
    directory = Path(directory).resolve()
    spec = read_json(directory / "cohort.json")
    run_paths = {Path(p).resolve() for p in spec.get("campaigns", [])}
    states, groups, warnings = [], {}, []
    for path in spec.get("series", []):
        path = Path(path).resolve()
        state = read_json(path / "state.json")
        states.append({"path": str(path), "status": state["status"]})
        run_paths.update(Path(c["run"]).resolve() for c in state["campaigns"])
    for run in sorted(run_paths):
        cfg = read_json(run / "config.json")
        state = read_json(run / "state.json") if (run / "state.json").exists() else {"status": "prepared"}
        states.append({"path": str(run), "status": state["status"]})
        reward_hash = digest(read_json(run / "reward.json"))
        for target in cfg["targets"]:
            key = (target["id"], reward_hash)
            groups.setdefault(key, {"target_id": target["id"], "reward_sha256": reward_hash,
                "antigen_id": target.get("antigen_id", target["id"]), "tasks": 0, "task_statuses": Counter(),
                "inner_reward_calls": 0, "inner_pass_observations": 0, "independent_evaluations": 0,
                "independent_pass_observations": 0, "evaluated_sequences": set(), "passing_sequences": set(),
                "failed_rules": Counter(), "method_hashes": set(), "finished_native_captures": 0,
                "native_capture_failures": 0, "evidence": []})
        for path, status in task_records(run):
            row = groups[(status["target_id"], reward_hash)]
            row["tasks"] += 1
            row["task_statuses"][status["status"]] += 1
            attempt = path.parent / f"attempt-{status['attempt']:02d}"
            try:
                calls = inner_rewards(status, attempt)
                row["inner_reward_calls"] += len(calls)
                row["inner_pass_observations"] += sum(c["status"] == "pass" for call in calls for c in call["candidates"])
            except (OSError, ValueError) as exc:
                warnings.append({"path": str(path), "stage": "inner_evidence", "error": str(exc)})
            trajectory = status.get("process", {}).get("trajectory")
            if trajectory:
                row["finished_native_captures"] += trajectory.get("status") == "captured"
                row["native_capture_failures"] += trajectory.get("status") != "captured"
            if status.get("pipeline"):
                row["method_hashes"].add(status["pipeline"]["content_sha256"])
            evaluation = status.get("evaluation", {})
            if status.get("status") != "evaluated" or not evaluation.get("complete_batch"):
                continue
            candidates = read_json(attempt / "evaluation/candidates.json")
            replay = status.get("pipeline_replay", {})
            if replay.get("status") != "replayed" or digest(candidates) != replay.get("candidate_sha256"):
                warnings.append({"path": str(path), "stage": "independent_evaluation", "error": "candidate/replay identity not verified"})
                continue
            by_id = {c["id"]: c for c in candidates}
            for result in evaluation["candidates"]:
                sequence_hash = digest(by_id[result["id"]]["sequence"])
                row["independent_evaluations"] += 1
                row["evaluated_sequences"].add(sequence_hash)
                row["failed_rules"].update(result["failed_rules"])
                if result["status"] == "pass":
                    row["independent_pass_observations"] += 1
                    row["passing_sequences"].add(sequence_hash)
                row["evidence"].append({"task": str(path), "candidate_id": result["id"],
                    "sequence_sha256": sequence_hash, "status": result["status"],
                    "failed_rules": result["failed_rules"], "report": str(attempt / "evaluation/reward-report.json")})
    rows = []
    for row in groups.values():
        row["unique_evaluated_sequences"] = len(row["evaluated_sequences"])
        row["unique_passing_sequences"] = len(row["passing_sequences"])
        row["unique_methods"] = len(row["method_hashes"])
        rows.append({k: sorted(v) if isinstance(v, set) else dict(v) if isinstance(v, Counter) else v for k, v in row.items()})
    value = {"updated_at": now(), "state": {"status": "running" if any(s["status"] in ("prepared", "running") for s in states) else "finished"},
        "runs": states, "targets": rows, "warnings": warnings,
        "scope": "Each row uses its own frozen target protocol. Independent results require method replay; unique hits deduplicate binder sequence within target/protocol. Inner passes are provisional observations. Native capture counts are not SFT-readiness claims. Zero evaluated means not yet measured, not failure."}
    write_json(directory / "comparison.json", value)
    lines = ["# 过夜多抗原探索", "", f"更新：{value['updated_at']}；状态：{value['state']['status']}。", "",
        "| 靶点/区域 | 已建任务 | 内部完整评估 | 内部通过记录 | 独立复核 | 独立通过记录 | 去重通过序列 | 已结束原生会话 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['target_id']} | {r['tasks']} | {r['inner_reward_calls']} | {r['inner_pass_observations']} | {r['independent_evaluations']} | {r['independent_pass_observations']} | {r['unique_passing_sequences']} | {r['finished_native_captures']} |")
    lines += ["", "内部通过需经源码独立重跑与外部复核。重复序列在同一靶点/协议内去重；不同表位的行不能直接相加当作不同抗体数。尚未评估不等于失败。计算通过不代表实验结合。",
              "逐项失败、任务状态、来源和读取问题见 comparison.json；原生会话数量不代表 SFT 已就绪。", ""]
    (directory / "comparison.md").write_text("\n".join(lines))
    return value


def compare_series(directory):
    """Compare completed measurements while preserving all original run files."""
    root = directory.parent.parent
    spec = read_json(directory / "series.json")
    state = read_json(directory / "state.json")
    runs = [("baseline", root / spec["baseline_run"])] if spec.get("baseline_run") else []
    runs += [(str(entry["index"]), root / "runs" / Path(entry["run"]).name) for entry in state["campaigns"]]
    seen, rows, evidence = set(), [], {}
    for label, run in runs:
        run_state = read_json(run / "state.json") if (run / "state.json").exists() else {"status": "prepared"}
        evaluations, sequences, methods, inner, calls = [], set(), set(), 0, []
        for path, status in task_records(run):
            evidence[str(path.relative_to(root))] = file_hash(path)
            inner += len(inner_rewards(status, path.parent / f"attempt-{status['attempt']:02d}"))
            evaluation = status.get("evaluation", {})
            if evaluation.get("complete_batch"):
                evaluations.append(evaluation)
                candidates = read_json(path.parent / f"attempt-{status['attempt']:02d}/evaluation/candidates.json")
                sequences.update(digest(c["sequence"]) for c in candidates)
            if status.get("pipeline"):
                methods.add(status["pipeline"]["content_sha256"])
        for path in sorted(run.glob("round-*/**/control/process.json")):
            process = read_json(path)
            if process.get("role") in ("planner", "worker"):
                calls.append(process_cost(path))
        usage = Counter()
        for call in calls:
            usage.update(call.get("usage", {}))
        metrics = {name: max((c["checks"][name]["raw_value"] for e in evaluations for c in e["candidates"]), default=None)
                   for name in ("external_plddt", "external_iptm", "ipsae")}
        passed = sum(e["passed_count"] for e in evaluations)
        evaluated = sum(e["evaluated_count"] for e in evaluations)
        rows.append({"label": label, "run": str(run.relative_to(root)), "status": run_state["status"],
            "elapsed_seconds": run_state.get("elapsed_seconds"), "stop_reason": run_state.get("stop_reason"),
            "evaluated": evaluated, "passed": passed, "pass_rate": passed / evaluated if evaluated else None,
            "inner_reward_calls": inner, "unique_final_sequences": len(sequences),
            "new_final_sequences": len(sequences - seen), "sequence_hashes": sorted(sequences),
            "unique_method_bundles": len(methods), "agent_token_usage": dict(usage), "best_final_metrics": metrics,
            "agent_token_usage_complete": bool(calls) and all(c["usage_complete"] for c in calls),
            "retrieved_experience_count": len({e["id"] for p in run.glob("round-*/retrieved-experiences.json") for e in read_json(p)})})
        seen.update(sequences)
    value = {"series": str(directory.relative_to(root)), "state": state, "runs": rows,
        "evidence_sha256": evidence,
        "interpretation": "Sequential adaptive exploration, not independent statistical replicates. Confidence, passing individual gates and distinct method hashes do not demonstrate binding efficacy or improved hit rate."}
    write_json(directory / "comparison.json", value)
    lines = ["# 连续自主探索比较", "", "各次探索共享历史经验，协议版本以各运行快照为准。它们不是独立统计重复，0/0表示尚无最终候选可评。", "",
        "| 运行 | 状态 | 完整通过/评测 | 内部Reward | 新序列数 | 最佳pLDDT | 最佳ipTM | 最佳ipSAE |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for row in rows:
        m = row["best_final_metrics"]
        lines.append(f"| {row['label']} | {row['status']} | {row['passed']}/{row['evaluated']} | {row['inner_reward_calls']} | {row['new_final_sequences']} | {m['external_plddt']} | {m['external_iptm']} | {m['ipsae']} |")
    lines += ["", "内部Reward包括中断任务已完成且有完整报告的调用，未完成调用不计入。成本完整性见agent_token_usage_complete；为false时仅为已记录下限。",
        "各指标的最大值可能来自不同候选，不拼成一个虚构的最优候选。新序列数相对于表中此前运行；源码哈希变化不等于方法质量提升。详细成本、停止原因及证据索引见 comparison.json。", ""]
    (directory / "comparison.md").write_text("\n".join(lines))
    return value


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("--series", action="store_true", help="Compare the bounded series with its baseline")
    parser.add_argument("--output", type=Path, help="Write a campaign audit separately from original reports")
    args = parser.parse_args()
    if args.series:
        if args.output:
            parser.error("--output applies to a campaign audit, not a series")
        value = compare_series(args.run.resolve())
        print({"series": value["series"], "status": value["state"]["status"], "runs": len(value["runs"])})
    else:
        value = report(args.run.resolve(), args.output.resolve() if args.output else None)
        print({"checks": value["checks"], "passed": value["passed_final_candidates"], "evaluated": value["evaluated_final_candidates"]})
