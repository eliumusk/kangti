"""One task: worker -> method replay -> independent scoring -> evidence."""
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from kangti.campaign import schema as schemas
from kangti.io import read_json, write_json, now
from kangti.campaign.experience import retrieve, remember
from kangti.records.evidence import summarize_task, collect_inner_calls
from kangti.campaign.methods import prepare_submission, snapshot_pipeline
from kangti.records.inputs import resolve_target
from kangti.runtime.process import gpu_lease
from kangti.scoring.evaluator import evaluate_submission


def collect_task_evidence(directory, status):
    """Preserve costs, measured work and an available method after any exit."""
    directory = Path(directory)
    process = directory / "control/process.json"
    if process.is_file():
        status["process"] = read_json(process)
    try:
        status["inner_calls"] = collect_inner_calls(directory / "work")
    except (OSError, ValueError, KeyError) as exc:
        status["evidence_error"] = str(exc)
    work = directory / "work"
    if not status.get("pipeline") and (work / "pipeline.json").is_file():
        try:
            context = read_json(work / "task.json")
            parent = (context.get("parent") or {}).get("pipeline")
            status["pipeline"] = snapshot_pipeline(work, "pipeline.json", directory / "pipeline-bundle",
                                                     parent, allow_unchanged=True)
            status["pipeline_unsubmitted"] = True
        except (OSError, ValueError, KeyError) as exc:
            status["checkpoint_error"] = str(exc)


def _target_brief(target):
    """Keep large target annotations in the run config, with paths as the interface."""
    keys = ("id", "antigen_id", "name", "task_mode", "binder_chain", "sequence_path", "structure_path",
            "sequence_sha256", "structure_sha256")
    return {key: target[key] for key in keys if key in target}


def _previous_index(round_dir):
    name = round_dir.name
    try:
        index = int(name.rsplit("-", 1)[1])
    except (IndexError, ValueError):
        return None
    if index <= 0:
        return None
    path = round_dir.parent / f"round-{index - 1:03d}" / "summary.json"
    return path if path.is_file() else None


def _entry_paths(context, previous, experiences, previous_index, experience_index):
    paths = [context["target"].get(key) for key in ("sequence_path", "structure_path")]
    paths += [context.get("config_path"), context.get("reward_path"), context.get("interface_path"),
              previous_index, experience_index]
    for entry in list(previous) + list(experiences):
        paths.extend([entry.get("workspace"), entry.get("experience_record"),
                      (entry.get("pipeline") or {}).get("bundle_path")])
        replay = entry.get("pipeline_replay") or {}
        paths.append(replay.get("workspace"))
    return list(dict.fromkeys(str(path) for path in paths if path))


@dataclass
class TaskExecutor:
    root: Path
    cfg: dict
    reward: dict
    reward_hash: str
    run_dir: Path
    prompt: str
    events: object
    cancel: object
    agent_call: Callable
    environment: Callable
    remaining: Callable

    def run(self, round_dir, task, previous):
        task_dir = round_dir / "tasks" / task["id"]
        status_path = task_dir / "status.json"
        if status_path.exists():
            status = read_json(status_path)
            complete = status.get("status") == "evaluated" and status.get("evaluation", {}).get("complete_batch")
            if complete or (not self.cfg.get("require_complete_evaluation") and status.get("status") in ("evaluated", "awaiting_evaluator", "worker_blocked")):
                return status
        task_dir.mkdir(parents=True, exist_ok=True)
        attempt = 1
        while (task_dir / f"attempt-{attempt:02d}").exists():
            attempt += 1
        directory = task_dir / f"attempt-{attempt:02d}"
        directory.mkdir()
        status = {"task_id": task["id"], "target_id": task["target_id"],
                  "direction": task["direction"], "parent_task_id": task["parent_task_id"],
                  "status": "running", "started_at": now(), "attempt": attempt,
                  "run_dir": str(self.run_dir), "round": round_dir.name,
                  "workspace": str(directory / "work"), "reward_sha256": self.reward_hash}
        write_json(status_path, status)
        self.events.emit("task_started", task_id=task["id"], round=round_dir.name, attempt=attempt)
        stage = "worker"
        try:
            target = resolve_target(self.root, self.run_dir,
                next(t for t in self.cfg["targets"] if t["id"] == task["target_id"]))
            parent = next((p for p in previous if p["task_id"] == task["parent_task_id"]), None)
            previous_index = _previous_index(round_dir)
            experience_index = round_dir / "retrieved-experiences.json"
            if experience_index.is_file():
                experiences = read_json(experience_index)
            else:
                experiences = retrieve(self.root, {target["id"]}, self.reward_hash,
                    self.cfg["exploration"]["memory_limit"], exclude_run=self.run_dir) if self.cfg.get("exploration") else []
                if self.cfg.get("exploration"):
                    write_json(experience_index, experiences)
            context = {"task": task, "target": target, "candidate_count": self.cfg["candidate_count"],
                       "reward": self.reward, "parent": parent,
                       "shared_cache": str(self.root / "shared" / "cache"),
                       "config_path": str(self.run_dir / "config.json"),
                       "reward_path": str(self.run_dir / "reward.json"),
                       "previous_index": str(previous_index) if previous_index else None,
                       "experience_index": str(experience_index) if experience_index.is_file() else None}
            interface = self.root / "docs/agent-interface.md"
            context["interface_path"] = str(interface) if interface.is_file() else None
            work = directory / "work"
            work.mkdir()
            if self.cfg.get("exploration"):
                # Opening a new direction must not discard measured feedback.
                # Explicit parent still determines workflow version ancestry.
                context["previous_round"] = [p for p in previous if p["target_id"] == target["id"]]
                context["experiences"] = experiences
                context["tools"] = self.cfg["toolbox"]["description"]
                context["gpu_tool_budget"] = task["gpu_calls"]
                context["tool_command"] = "python3 -m kangti tools"
                write_json(directory / "control/tool-context.json", {
                    "root": str(self.root), "workspace": str(work), "target": target,
                    "calculator": self.cfg["calculator"], "reward": self.reward,
                    "toolbox": self.cfg["toolbox"], "max_gpu_calls": task["gpu_calls"]})
            read_only_paths = _entry_paths(context, context.get("previous_round", []), experiences,
                                            previous_index, experience_index if experience_index.is_file() else None)
            context["read_only_paths"] = read_only_paths
            task_input = {
                "task": task, "target": _target_brief(target),
                "target_config_path": str(self.run_dir / "config.json"),
                "interface_path": context["interface_path"],
                "candidate_count": self.cfg["candidate_count"],
                "reward": {"version": self.reward.get("version"), "sha256": self.reward_hash,
                           "path": str(self.run_dir / "reward.json")},
                "parent": parent,
                "previous_round_index": str(previous_index) if previous_index else None,
                "experience_index": str(experience_index) if experience_index.is_file() else None,
                "previous_task_count": len(context.get("previous_round", [])),
                "experience_count": len(experiences),
                "workspace": str(work), "read_only_paths": read_only_paths,
            }
            write_json(work / "task.json", task_input)
            with gpu_lease(self.root, self.cfg.get("gpu_ids", []), self.remaining(),
                           self.cfg.get("minimum_free_gpu_mb", 12000), self.cancel) as gpu:
                status["gpu_id"] = gpu
                timeout = min(task.get("timeout_seconds", self.cfg["timeout_seconds"]), self.remaining())
                if self.cfg.get("exploration"):
                    # Calculate after acquiring the lease, so queue time does not
                    # consume the worker's advertised wall-clock allowance.
                    reserve = self.cfg["exploration"].get("submission_reserve_seconds", 0)
                    context["budget"] = {"deadline_unix": time.time() + timeout,
                        "timeout_seconds": timeout, "submission_reserve_seconds": min(reserve, timeout / 2)}
                    task_input["budget"] = context["budget"]
                    write_json(work / "task.json", task_input)
                    tool_context = read_json(directory / "control/tool-context.json")
                    write_json(directory / "control/tool-context.json", tool_context | {"budget": context["budget"]})
                prompt_entry = {"task": task, "target": task_input["target"],
                    "interface_path": context["interface_path"],
                    "reward": task_input["reward"], "parent": parent,
                    "previous_round_index": task_input["previous_round_index"],
                    "experience_index": task_input["experience_index"],
                    "current_workspace": str(work), "task_record": str(status_path),
                    "read_only_paths": read_only_paths}
                prompt = self.prompt + "\n\n本任务入口索引（详细结果和源码按需读取）：\n" + \
                    json.dumps(prompt_entry, ensure_ascii=False, indent=2) + (
                    "\n只在当前工作目录写入，不修改共享或历史产物，不另行启动 Agent。"
                    "交付使用 workspace 内相对路径，最后按 schema 返回 JSON。"
                )
                schema = schemas.PIPELINE_RESULT if self.cfg.get("exploration") else schemas.RESULT
                final, process = self.agent_call(directory, prompt, schema, timeout, gpu)
                status.update(process=process, answer=final)
                # A depleted search budget must not discard a declared method.
                # Preserve the original answer; replay and scoring validate the
                # artifacts independently, including failing scientific results.
                declared_submission = bool(self.cfg.get("exploration") and
                    final.get("pipeline_file") and final.get("candidates_file"))
                if final.get("status") == "blocked" and not declared_submission:
                    status["status"] = "worker_blocked"
                elif final.get("status") not in ("completed", "blocked"):
                    raise ValueError("Worker returned an unsupported status")
                else:
                    if final.get("status") == "blocked":
                        status["submission_from_blocked_worker"] = True
                        self.events.emit("blocked_submission_review", task_id=task["id"],
                                         reason="Worker declared candidate and pipeline artifacts")
                    env = self.environment()
                    env["CUDA_VISIBLE_DEVICES"] = "" if gpu is None else str(gpu)
                    stage = "workflow" if self.cfg.get("exploration") else "evaluation"
                    evaluation_work, candidate_file = prepare_submission(
                        self.root, self.cfg, directory, final, context, self.remaining(), env, self.cancel, gpu, status)
                    if "pipeline_replay" in status:
                        self.events.emit("pipeline_replayed", task_id=task["id"],
                            pipeline_sha256=status["pipeline"]["content_sha256"],
                            parent_sha256=status["pipeline"]["parent_sha256"])
                    stage = "evaluation"
                    status.update(evaluate_submission(self.root, self.cfg, self.reward, evaluation_work,
                        candidate_file, target, directory / "evaluation",
                        min(self.cfg.get("evaluation_timeout_seconds", self.cfg["timeout_seconds"]), self.remaining()), env, self.cancel))
        except Exception as exc:
            failure = "workflow_failed" if self.cfg.get("exploration") and stage == "workflow" else "runtime_failed"
            status.update(status=failure, error=str(exc), failed_stage=stage, training_eligible=False)
            replay_error = directory / "pipeline-execution/control/stderr.log"
            if failure == "workflow_failed" and replay_error.exists():
                status["error"] += "\n" + replay_error.read_text(errors="replace")[-4000:]
        status["finished_at"] = now()
        if self.cfg.get("exploration"):
            collect_task_evidence(directory, status)
            status["experience_id"] = remember(self.root, self.run_dir, round_dir.name, status,
                                               self.reward_hash, summarize_task(status))
        write_json(status_path, status)
        self.events.emit("task_finished", task_id=task["id"], round=round_dir.name,
                         status=status["status"], pass_rate=status.get("evaluation", {}).get("pass_rate"))
        return status
