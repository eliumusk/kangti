"""Campaign lifecycle: configuration, planning, execution and durable progress."""
import concurrent.futures
import os
from pathlib import Path
import shutil
import threading
import time

from kangti.agents.codex import CodexBackend
from kangti.agents.kimi import KimiBackend
from kangti.campaign.config import load_campaign_config, validate_config
from kangti.records.events import EventLog
from kangti.io import digest, inside, lock, now, print_status, read_json, write_json
from kangti.scoring.rules import validate_reward
from kangti.records.inputs import snapshot_inputs
from kangti.scoring.protocol import verify_reward_lock
from kangti.records.evidence import summarize_task, write_report
from kangti.runtime.budget import RunBudget
from kangti.campaign.experience import retrieve
from kangti.campaign.tasks import TaskExecutor
from kangti.campaign.planning import Planner




class Campaign:
    def __init__(self, root, config=None, run_dir=None, cancel=None):
        self.root = Path(root).resolve()
        self.cancel = cancel or threading.Event()
        if run_dir:
            self.run_dir = Path(run_dir).resolve()
            if not self.run_dir.is_relative_to((self.root / "runs").resolve()):
                raise ValueError("Run must belong to this project")
            execution = self.run_dir / "execution.json"
            if execution.exists() and Path(read_json(execution)["source_root"]) != self.root:
                raise ValueError("Resume this run using the release recorded in execution.json")
            self.cfg = read_json(self.run_dir / "config.json")
            self.reward = read_json(self.run_dir / "reward.json")
            self.prompt = (self.run_dir / "worker_prompt.md").read_text()
            planner = self.run_dir / "planner_prompt.md"
            self.planner_prompt = (planner if planner.exists() else self.root / "prompts/exploration-planner.md").read_text()
        else:
            self.cfg, sources = load_campaign_config(self.root, config)
            self.reward = read_json(inside(self.root, self.cfg["reward_config"]))
            validate_reward(self.reward)
            verify_reward_lock(self.root, self.cfg, self.reward)
            self.prompt = inside(self.root, self.cfg["worker_prompt"]).read_text()
            self.planner_prompt = inside(self.root, self.cfg.get("planner_prompt", "prompts/exploration-planner.md")).read_text()
            stamp = now().replace(":", "").replace("+", "-")
            self.run_dir = (self.root / "runs").resolve() / f'{self.cfg["name"]}-{stamp}'
            self.run_dir.mkdir(parents=True)
            write_json(self.run_dir / "config.json", self.cfg)
            write_json(self.run_dir / "config-sources.json", sources)
            for source in sources:
                dest = self.run_dir / "config-sources" / source["path"]
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(self.root / source["path"], dest)
            write_json(self.run_dir / "reward.json", self.reward)
            (self.run_dir / "worker_prompt.md").write_text(self.prompt)
            (self.run_dir / "planner_prompt.md").write_text(self.planner_prompt)
            snapshot_inputs(self.root, self.run_dir, self.cfg["targets"])
        validate_config(self.cfg)
        validate_reward(self.reward)
        verify_reward_lock(self.root, self.cfg, self.reward)
        self.reward_hash = digest(self.reward)
        self.deadline = None
        self.events = EventLog(self.run_dir / "events.jsonl")

    def remaining(self):
        return max(0, self.deadline - time.monotonic())

    def environment(self):
        env = os.environ.copy()
        cache = self.root / "shared" / "cache"
        env["HF_HOME"] = str(cache / "huggingface")
        env["TORCH_HOME"] = str(cache / "torch")
        env["XDG_CACHE_HOME"] = str(cache / "xdg")
        # A task receives no GPU unless it holds a lease.
        env["CUDA_VISIBLE_DEVICES"] = ""
        env.update(self.cfg.get("environment", {}))
        return env

    def agent_call(self, directory, prompt, schema, timeout, gpu=None):
        role = "planner" if "tasks" in schema["properties"] else "worker"
        backend = self.cfg.get(role + "_backend", "codex")
        backends = {"codex": CodexBackend, "kimi": KimiBackend}
        if backend not in backends:
            raise ValueError(f"Agent backend {backend!r} is not connected")
        return backends[backend](self.root, self.cfg, self.cancel, self.environment).call(
            directory, prompt, schema, timeout, gpu)

    def plan(self, round_dir, previous):
        experiences = []
        if self.cfg.get("exploration") and not (round_dir / "plan.json").exists():
            experiences = retrieve(self.root, {t["id"] for t in self.cfg["targets"]}, self.reward_hash,
                self.cfg["exploration"]["memory_limit"], exclude_run=self.run_dir)
        service = Planner(run_dir=self.run_dir, cfg=self.cfg, reward=self.reward, worker_prompt=self.prompt,
            planner_prompt=self.planner_prompt, events=self.events,
            agent_call=self.agent_call, remaining=self.remaining)
        return service.run(round_dir, previous, experiences)

    def task(self, round_dir, task, previous):
        service = TaskExecutor(root=self.root, cfg=self.cfg, reward=self.reward,
            reward_hash=self.reward_hash, run_dir=self.run_dir, prompt=self.prompt,
            events=self.events, cancel=self.cancel, agent_call=self.agent_call,
            environment=self.environment, remaining=self.remaining)
        return service.run(round_dir, task, previous)

    def execute(self):
        with lock(self.run_dir / ".runner.lock"):
            state_path = self.run_dir / "state.json"
            state = read_json(state_path) if state_path.exists() else {
                "created_at": now(), "elapsed_seconds": 0, "reward_sha256": self.reward_hash,
                "config_sha256": digest(self.cfg), "completed_rounds": 0}
            if state["reward_sha256"] != self.reward_hash or state["config_sha256"] != digest(self.cfg):
                raise ValueError("Run configuration changed; start a new run")
            if state.get("status") == "completed":
                return self.run_dir
            budget = RunBudget(state, self.cfg["budget_seconds"])
            self.deadline = budget.deadline
            state.pop("error", None)
            state.pop("failed_round", None)
            state.update(status="running", last_started_at=now())
            write_json(state_path, state)
            self.events.emit("campaign_started", reward_version=self.reward["version"],
                             reward_sha256=self.reward_hash, config_sha256=digest(self.cfg))
            print_status(f"RUN {self.run_dir}")
            previous = []
            try:
                if self.cfg.get("kind") == "antibody" and not self.cfg.get("evaluator"):
                    raise RuntimeError("Biological metric calculator is not connected; prepare-only is available")
                for round_index in range(self.cfg["rounds"]):
                    verify_reward_lock(self.root, self.cfg, self.reward)
                    if self.cancel.is_set() or self.remaining() <= 0:
                        state["status"] = "cancelled" if self.cancel.is_set() else "budget_exhausted"
                        break
                    round_dir = self.run_dir / f"round-{round_index:03d}"
                    round_dir.mkdir(exist_ok=True)
                    if (round_dir / "summary.json").exists():
                        previous = read_json(round_dir / "summary.json")
                        continue
                    plan = self.plan(round_dir, previous)
                    if self.cfg.get("exploration") and not plan["tasks"]:
                        state.update(status="completed", stop_reason=plan["rationale"])
                        write_json(round_dir / "summary.json", [])
                        break
                    print_status(f"ROUND {round_index}: {len(plan['tasks'])} tasks")
                    results = []
                    with concurrent.futures.ThreadPoolExecutor(max_workers=self.cfg["max_parallel"]) as pool:
                        futures = [pool.submit(self.task, round_dir, task, previous) for task in plan["tasks"]]
                        for future in concurrent.futures.as_completed(futures):
                            result = future.result()
                            results.append(result)
                            print_status(f"  {result['task_id']}: {result['status']} rate={result.get('evaluation', {}).get('pass_rate')}")
                    previous = [summarize_task(r) for r in sorted(results, key=lambda r: r["task_id"])]
                    if self.cancel.is_set() or self.remaining() <= 0:
                        state["status"] = "cancelled" if self.cancel.is_set() else "budget_exhausted"
                        break
                    if any(r["status"] == "runtime_failed" for r in results):
                        # Do not optimize around an infrastructure failure or commit this round.
                        # Resume preserves successful siblings and retries only failed attempts.
                        state.update(status="failed", error="Task runtime failure; inspect results.json",
                                     failed_round=round_index)
                        break
                    if self.cfg.get("require_complete_evaluation") and any(
                            (r["status"] != "evaluated" or not r.get("evaluation", {}).get("complete_batch"))
                            and not (self.cfg.get("exploration") and r["status"] in ("worker_blocked", "workflow_failed"))
                            for r in results):
                        state.update(status="failed", error="Real pilot requires every task and every metric to complete",
                                     failed_round=round_index)
                        break
                    write_json(round_dir / "summary.json", previous)
                    state["completed_rounds"] = round_index + 1
                    budget.checkpoint(state)
                    write_json(state_path, state)
                else:
                    state["status"] = "completed"
            except Exception as exc:
                state.update(status="failed", error=str(exc))
            finally:
                budget.checkpoint(state)
                state["finished_at"] = now()
                write_json(state_path, state)
                self.report()
                self.events.emit("campaign_finished", status=state["status"], elapsed_seconds=state["elapsed_seconds"])
            return self.run_dir

    def report(self):
        write_report(self.run_dir, self.cfg, self.reward)
