"""Planning and plan validation, independent of task execution."""
import json
from copy import deepcopy
from collections import Counter
from dataclasses import dataclass
from typing import Callable
from kangti.campaign import schema as schemas
from kangti.io import digest, read_json, write_json, safe_id


def validate_plan(plan, cfg, previous):
    tasks = plan.get("tasks", [])
    if (cfg.get("exploration") and len(tasks) > cfg["tasks_per_round"]) or (not cfg.get("exploration") and len(tasks) != cfg["tasks_per_round"]):
        raise ValueError("Planner did not return the configured number of tasks")
    targets = {t["id"] for t in cfg["targets"]}
    parent_targets = {p["task_id"]: p["target_id"] for p in previous}
    ids = []
    for t in tasks:
        ids.append(safe_id(t["id"]))
        if t["target_id"] not in targets or not t.get("prompt") or not t.get("direction"):
            raise ValueError("Invalid target or empty task")
        parent = t.get("parent_task_id", "")
        if parent and parent_targets.get(parent) != t["target_id"]:
            raise ValueError("Parent must be a task for the same target from the previous round")
        if cfg.get("exploration"):
            for key, maximum in (("gpu_calls", cfg["exploration"]["max_gpu_calls_per_task"]),
                                 ("timeout_seconds", cfg["timeout_seconds"])):
                if type(t.get(key)) is not int or not 1 <= t[key] <= maximum:
                    raise ValueError(f"Planner {key} exceeds the configured task budget")
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate task IDs in one round")
    if tasks:
        counts = Counter(t["target_id"] for t in tasks)
        if any(counts[target] < cfg.get("minimum_tasks_per_target", 0) for target in targets):
            raise ValueError("Plan does not meet the configured coverage for every target")
    return plan


@dataclass
class Planner:
    run_dir: object
    cfg: dict
    reward: dict
    worker_prompt: str
    planner_prompt: str
    events: object
    agent_call: Callable
    remaining: Callable

    def run(self, round_dir, previous, experiences=()):
        path = round_dir / "plan.json"
        if path.exists():
            return validate_plan(read_json(path), self.cfg, previous)
        previous_index = None
        try:
            round_index = int(round_dir.name.rsplit("-", 1)[1])
            if round_index > 0:
                candidate = round_dir.parent / f"round-{round_index - 1:03d}" / "summary.json"
                previous_index = candidate if candidate.is_file() else None
        except (IndexError, ValueError):
            round_index = 0
        experience_index = round_dir / "retrieved-experiences.json"
        if self.cfg.get("exploration"):
            write_json(round_dir / "retrieved-experiences.json", experiences)
        directory = round_dir / "planner"
        # Failed planner attempts remain intact on resume.
        attempt = 1
        while (directory / f"attempt-{attempt:02d}").exists():
            attempt += 1
        attempt_dir = directory / f"attempt-{attempt:02d}"
        attempt_dir.mkdir(parents=True)
        entry = {
            "kind": self.cfg["kind"], "round": round_index,
            "target_ids": [target["id"] for target in self.cfg["targets"]],
            "target_config": str(self.run_dir / "config.json"),
            "reward": {"version": self.reward.get("version"), "sha256": digest(self.reward),
                       "path": str(self.run_dir / "reward.json")},
            "tasks_per_round": self.cfg["tasks_per_round"],
            "candidate_count_per_task": self.cfg["candidate_count"],
            "exploration": self.cfg.get("exploration"), "timeout_seconds": self.cfg["timeout_seconds"],
            "campaign_remaining_seconds": round(self.remaining(), 1),
            "minimum_tasks_per_target": self.cfg.get("minimum_tasks_per_target", 0),
            "previous_round_index": str(previous_index) if previous_index else None,
            "experience_index": str(experience_index) if experience_index.is_file() else None,
            "worker_instructions": str(self.run_dir / "worker_prompt.md"),
            "current_workspace": str(attempt_dir / "work"),
        }
        entry["read_only_paths"] = [path for path in (
            entry["target_config"], entry["reward"]["path"], entry["worker_instructions"],
            entry["previous_round_index"], entry["experience_index"],
            *[item.get("experience_record") for item in experiences],
            *[item.get("workspace") for item in [*experiences, *previous]]) if path]
        write_json(attempt_dir / "input-index.json", entry)
        prompt = self.planner_prompt + "\n\n本轮入口索引（历史结果和配置按需读取）：\n" + \
            json.dumps(entry, ensure_ascii=False, indent=2)
        schema = deepcopy(schemas.EXPLORATION_PLAN if self.cfg.get("exploration") else schemas.PLAN)
        schema["properties"]["tasks"]["items"]["properties"]["parent_task_id"] = {
            "type": "string", "enum": ["", *dict.fromkeys(p["task_id"] for p in previous)],
            "description": "同一 run 上一轮同目标的任务 ID；新方向及跨 run 经验参考填空字符串，历史方法用路径引用。"}
        plan, _ = self.agent_call(attempt_dir, prompt, schema,
                                  min(self.cfg.get("planner_timeout_seconds", self.cfg["timeout_seconds"]), self.remaining()))
        validate_plan(plan, self.cfg, previous)
        write_json(path, plan)
        self.events.emit("round_planned", round=round_dir.name, task_ids=[t["id"] for t in plan["tasks"]])
        return plan
