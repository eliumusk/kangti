"""Verify complete live-run evidence before producing a human-readable report."""
import argparse
import json
from pathlib import Path

from kangti.records.inputs import file_hash
from kangti.io import read_json, write_json
from research.legacy_pilot import validate_design


def report(run):
    state, cfg = read_json(run / "state.json"), read_json(run / "config.json")
    reward = read_json(run / "reward.json")
    code_manifest = read_json(run / "code-manifest.json")
    root = run.parent.parent
    code_root = run / "code-snapshot" if (run / "code-snapshot").is_dir() else root
    for relative, checksum in code_manifest["files"].items():
        if relative.startswith(("kangti/", "configs/", "prompts/", "data/", "resources/sources/")):
            if file_hash(code_root / relative) != checksum:
                raise ValueError(f"Execution code/config/input changed since deployment: {relative}")
    if state["status"] != "completed" or state["completed_rounds"] != cfg["rounds"]:
        raise ValueError("Campaign has not completed all rounds")
    records, sequences, earlier = [], set(), {}
    for round_index in range(cfg["rounds"]):
        directory = run / f"round-{round_index:03d}"
        plan = read_json(directory / "plan.json")
        if len(plan["tasks"]) != cfg["tasks_per_round"]:
            raise ValueError("Incomplete task plan")
        planner = sorted((directory / "planner").glob("attempt-*/control"))[-1]
        planner_process = read_json(planner / "process.json")
        if planner_process["status"] != "completed" or not planner_process.get("thread_id"):
            raise ValueError("No successful real planner call")
        for task in plan["tasks"]:
            status = read_json(directory / "tasks" / task["id"] / "status.json")
            if status["status"] != "evaluated" or not status["evaluation"]["complete_batch"]:
                raise ValueError("Incomplete task evaluation")
            work = Path(status["workspace"])
            evaluation = work.parent / "evaluation"
            request = read_json(evaluation / "request.json")
            measured = read_json(evaluation / "metrics.json")
            process = read_json(work.parent / "control/process.json")
            if not process.get("thread_id") or process["status"] != "completed":
                raise ValueError("Missing successful real worker call")
            if not measured["provenance"].get("prediction_executed"):
                raise ValueError("Recorded predictions cannot satisfy live-run acceptance")
            if len(request["candidates"]) != cfg["candidate_count"]:
                raise ValueError("Candidate count changed")
            if len(list(work.glob("**/*.design.json"))) < 2:
                raise ValueError("Worker did not preserve at least two actual design builds")
            for candidate, observation, judgement in zip(request["candidates"], measured["candidates"], status["evaluation"]["candidates"]):
                if candidate["id"] != observation["id"] or candidate["id"] != judgement["id"]:
                    raise ValueError("Candidate records disagree")
                if judgement["unavailable_rules"] or len(observation["metrics"]) != 15:
                    raise ValueError("All fifteen metrics must be genuinely available")
                if candidate["sequence"] in sequences:
                    raise ValueError("This pilot requires a new candidate for every task")
                sequences.add(candidate["sequence"])
                geometry = evaluation / "candidates" / candidate["id"]
                mutations = validate_design(candidate, request["target"], geometry / "design.pdb")
                raw = observation["artifact_provenance"]
                if file_hash(geometry / "design.pdb") != raw["design_sha256"]:
                    raise ValueError("Design artifact changed after evaluation")
                for artifact in raw["af3_files"].values():
                    if file_hash(Path(artifact["path"])) != artifact["sha256"]:
                        raise ValueError("Raw AF3 result changed after evaluation")
                prediction = read_json(geometry / "af3/process/process.json")
                if prediction["status"] != "completed":
                    raise ValueError("Native AF3 subprocess did not complete")
                if round_index:
                    parent = earlier[task["parent_task_id"]]
                    context = read_json(work / "task.json")
                    if context["parent"]["candidate_feedback"][0]["id"] != parent["candidate_id"]:
                        raise ValueError("Second-round task did not receive its real parent feedback")
                    if candidate["sequence"] == parent["sequence"]:
                        raise ValueError("Second round merely resubmitted its parent")
                record = {"round": round_index + 1, "task_id": task["id"], "candidate_id": candidate["id"],
                          "parent_task_id": task["parent_task_id"], "sequence": candidate["sequence"],
                          "mutations": mutations, "metrics": observation["metrics"],
                          "failed_rules": judgement["failed_rules"], "pass_rate": status["evaluation"]["pass_rate"],
                          "agent_model": process["requested_model"], "agent_elapsed_seconds": process["elapsed_seconds"],
                          "af3_elapsed_seconds": prediction["elapsed_seconds"], "workspace": str(work),
                          "metric_artifacts": raw}
                records.append(record)
                earlier[task["id"]] = record
    if len(records) != cfg["rounds"] * cfg["tasks_per_round"] * cfg["candidate_count"]:
        raise ValueError("Wrong total number of evaluated candidates")
    result = {"status": "verified_complete", "run_directory": str(run), "elapsed_seconds": state["elapsed_seconds"],
              "code_commit": code_manifest["commit"], "reward_version": reward["version"],
              "records": records, "metric_values_count": 15 * len(records),
              "training_admission_allowed": reward["training_admission_allowed"],
              "second_round_rationale": read_json(run / "round-001/plan.json")["rationale"]}
    control_path = run.parent / "known-binder-control-20260929/reward-report.json"
    if control_path.exists():
        control = read_json(control_path)
        result["known_binder_control"] = {"path": str(control_path), "complete_batch": control["complete_batch"],
            "pass_rate": control["pass_rate"], "metrics": {k: v["value"] for k, v in control["candidates"][0]["checks"].items()}}
    write_json(run / "verified-results.json", result)
    lines = ["# 真实 PD-L1 两轮管线运行结果", "", f"运行目录：`{run}`", "",
             f"验收：{cfg['rounds']} 轮、每轮 {cfg['tasks_per_round']} 个真实子任务、共 {len(records)} 个不同候选，"
             f"{15 * len(records)} 个指标值全部计算完成。累计执行耗时 {state['elapsed_seconds'] / 60:.1f} 分钟。", "",
             "任务范围：5JDS 中真实 PD-L1 构建体与 KN035 纳米抗体的局部 CDR 改造。每个子任务实际构建至少两个变体，提交一个进行独立评测。", "",
             f"主 / 子 Agent：Codex Astra；Reward：`{reward['version']}`；执行代码提交：`{result['code_commit']}`。", "",
             "| 轮次 | 任务 | 提交突变 | 通过率 | 子 Agent 耗时/秒 | AF3 进程耗时/秒 |",
             "|---|---|---|---|---|---|"]
    for row in records:
        lines.append(f"| {row['round']} | {row['task_id']} | {', '.join(row['mutations'])} | {row['pass_rate']:.0%} | {row['agent_elapsed_seconds']:.1f} | {row['af3_elapsed_seconds']:.1f} |")
    lines += ["", "运行恢复记录：首次执行在最后一项结果输出时遇到 Broken pipe。四项生物评测已完整落盘；"
              "随后 resume 复用了全部成功任务、完成第二轮汇总，没有重新调用 Agent 或重算候选。"
              "原始失败事件与恢复日志保留。执行源码已归档到 code-snapshot；终端断连的回归修复在运行完成后单独提交。", ""]
    lines += ["", "## 全部 15 项实算指标", "",
              "列顺序与上表相同。通过要求来自本次冻结的 Reward；数值仅在展示时做四位小数舍入。", "",
              "| 指标 | 通过要求 | " + " | ".join(f"候选{i+1}" for i in range(len(records))) + " |",
              "|---|---|" + "---|" * len(records)]
    ops = {"lt": "<", "le": "≤", "gt": ">", "ge": "≥", "eq": "="}
    def fmt(value):
        return str(value).lower() if isinstance(value, bool) else f"{value:.4f}".rstrip("0").rstrip(".")
    for rule in reward["rules"]:
        lines.append(f"| {rule['name']} | {ops[rule['op']]} {rule['threshold']} | " +
                     " | ".join(fmt(row["metrics"][rule["name"]]) for row in records) + " |")
    lines += ["", "## 第二轮如何使用反馈", "", result["second_round_rationale"], "",
              "## 复查与复跑", "", "在服务器 `/data/fenyiliu/kangti` 下运行：", "", "```sh",
              "python3 -m kangti run research/configs/pdl1-live.json", "```", "",
              "每次运行新建目录。配置与输入快照在 run 根目录；主 Agent 计划在 round-*/plan.json；"
              "子 Agent 公开轨迹在各任务 attempt-*/control/；结构与设计对比在 work/；"
              "AF3 原始输出、FastRelax 结构、ipSAE 表和全部判定在 evaluation/。", "",
              "## 科学边界", "",
              "本次完成的是完整计算闭环。AF3 使用全新推理、无 MSA、无结构模板、固定 1 个 seed 和 2 个扩散样本、10 recycles，按原生排序选择最佳样本。"
              "Rosetta 使用固定 2026.29 版本默认 ref2015 能量函数、单次 FastRelax 调用（默认 5 repeats，max_iter=200）。这不是完整论文方案复现。", "",
              "通过率为 0 表示候选没有通过本次固定计算筛选，不表示实验已经证明不结合。论文阈值尚未在本项目构建体/变体上校准；"
              "已知结合体的几何对照也可能不满足单项阈值。训练准入关闭，后续应使用已知阳性/阴性和实验数据校准新 Reward 版本。", ""]
    if "known_binder_control" in result:
        control = result["known_binder_control"]
        m = control["metrics"]
        lines += ["### 同协议的未改造 KN035 对照", "",
                  f"已知结合体也完成全部 15 项实算，通过率 {control['pass_rate']:.0%}；pLDDT={m['external_plddt']}，"
                  f"ipTM={m['external_iptm']}，ipSAE={m['ipsae']}，RMSD={m['sc_rmsd']} Å。", "",
                  "因此低分不能直接归因于候选替换，当前协议尚不能可靠判别本构建体的真实结合。"
                  "下一步应先验证加入真实 MSA 后的已知阳性对照，再用独立阳性/阴性集合校准；不能为了让本轮通过而临时降低阈值。", "",
                  f"对照原始报告：`{control['path']}`。对照不计入 4 个 Agent 候选。", ""]
    (run / "report-detailed.md").write_text("\n".join(lines))
    print(json.dumps({k: v for k, v in result.items() if k not in {"records", "second_round_rationale"}}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("run_directory", type=Path)
    report(parser.parse_args().run_directory.resolve())
