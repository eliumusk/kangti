import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from kangti.io import digest, inside, read_json, write_json
from kangti.runtime.process import gpu_lease, run_process
from kangti.campaign.engine import Campaign
from kangti.campaign.planning import validate_plan
from kangti.campaign.config import load_config
from kangti.agents.codex import CodexBackend

ROOT = Path(__file__).resolve().parents[1]


class BoundaryTests(unittest.TestCase):
    def test_planner_and_worker_forward_configured_cli_feature_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = {"codex_disabled_features": ["multi_agent"]}
            def execute(argv, work, control, timeout, **kwargs):
                self.assertEqual(argv[argv.index("--disable") + 1], "multi_agent")
                (control / "stdout.jsonl").write_text("")
                write_json(control / "final.json", {"status": "fixture"})
                return {"status": "completed"}
            with patch("kangti.agents.codex.run_process", execute):
                backend = CodexBackend(root, cfg, None, lambda: {})
                for role, properties in (("planner", {"tasks": {}}), ("worker", {})):
                    backend.call(root / role, "fixture", {"properties": properties}, 10)

    def test_closed_progress_pipe_does_not_abort_work_or_python_shutdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "completed.txt"
            code = '''
import os, sys
from pathlib import Path
from kangti.io import print_status
reader, writer = os.pipe()
os.close(reader)
os.dup2(writer, sys.stdout.fileno())
os.close(writer)
print_status("first progress message")
Path(sys.argv[1]).write_text("work completed")
print_status("final progress message")
'''
            result = subprocess.run([sys.executable, "-c", code, str(marker)], cwd=ROOT,
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(marker.read_text(), "work completed")

    def test_one_gpu_is_never_leased_twice(self):
        with tempfile.TemporaryDirectory() as tmp:
            active, overlaps = [], []
            mutex = threading.Lock()
            def acquire():
                with gpu_lease(tmp, [0], 3, minimum_free_mb=1) as index:
                    with mutex:
                        if active:
                            overlaps.append(True)
                        active.append(index)
                    time.sleep(0.05)
                    with mutex:
                        active.pop()
            with patch("kangti.runtime.process.gpu_free_memory", return_value=24000):
                threads = [threading.Thread(target=acquire) for _ in range(2)]
                for thread in threads:
                    thread.start()
                for thread in threads:
                    thread.join()
            self.assertFalse(overlaps)

    def test_paths_cannot_escape_through_parent_or_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "work"
            root.mkdir()
            (root / "escape").symlink_to(Path(tmp))
            for value in ["../outside", "/etc/passwd", "escape/outside"]:
                with self.assertRaises(ValueError):
                    inside(root, value)

    def test_timeout_and_nonzero_exit_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_process([sys.executable, "-c", "import time; time.sleep(30)"], tmp, Path(tmp)/"timeout", 0.2)
            self.assertEqual(result["status"], "timeout")
            result = run_process([sys.executable, "-c", "raise SystemExit(2)"], tmp, Path(tmp)/"failure", 2)
            self.assertEqual(result["status"], "failed")

    def test_plan_cannot_inherit_other_target(self):
        cfg = {"tasks_per_round": 1, "targets": [{"id": "a"}, {"id": "b"}]}
        plan = {"tasks": [{"id": "new", "target_id": "b", "parent_task_id": "old", "direction": "d", "prompt": "p"}]}
        with self.assertRaises(ValueError):
            validate_plan(plan, cfg, [{"task_id": "old", "target_id": "a"}])


class RoundTripTests(unittest.TestCase):
    def test_pipeline_replay_outputs_are_scored_and_code_lineage_reaches_next_round(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("configs", "prompts", "scripts", "tests/fixtures", "research/configs"):
                shutil.copytree(ROOT / directory, root / directory)
            cfg = load_config(root, root / "tests/fixtures/configs/smoke.json")[0]
            cfg.update(rounds=2, tasks_per_round=1, candidate_count=1, execution_backend="docker",
                       require_complete_evaluation=True, calculator={},
                       toolbox={"description": {"notes": "fixture tools"}},
                       exploration={"max_gpu_calls_per_task": 2, "memory_limit": 3, "replay_timeout_seconds": 60})
            reward = read_json(root / cfg["reward_config"])
            cfg["reward_lock"] = {"reward_sha256": digest(reward), "calculator_sha256": digest({}), "files": {}}
            cfg["evaluator"][0] = sys.executable
            write_json(root / "configs/pipeline-fixture.json", cfg)
            inherited = []
            def agent(self, directory, prompt, schema, timeout, gpu=None):
                if "tasks" in schema["properties"]:
                    second = "round-001" in str(directory)
                    return {"rationale": "fixture", "tasks": [{"id": "two" if second else "one", "target_id": "quadratic",
                        "parent_task_id": "one" if second else "", "direction": "fixture", "prompt": "fixture",
                        "gpu_calls": 2, "timeout_seconds": 10}]}, {}
                work = Path(directory) / "work"
                context = read_json(work / "task.json")
                parent = context["parent"]
                if parent:
                    inherited.append(parent)
                (work / "workflow.py").write_text("# test-only pipeline fixture\n")
                write_json(work / "parameters.json", {"round": 2 if parent else 1})
                write_json(work / "pipeline.json", {"schema_version": 1, "name": "fixture", "version": "v1", "method": "fixture",
                    "change_summary": "fixture parameter update", "parent_sha256": parent["pipeline"]["content_sha256"] if parent else "",
                    "entrypoint": "workflow.py", "parameters": "parameters.json", "files": ["workflow.py", "parameters.json"]})
                write_json(work / "manual-candidates.json", [{"id": "fresh-replay", "x": 3, "metrics": {"squared_error": 999}}])
                return {"status": "completed", "candidates_file": "manual-candidates.json", "pipeline_file": "pipeline.json"}, {}
            def replay(root, cfg, directory, pipeline, context, timeout, env, cancel, gpu):
                work = Path(directory) / "work"
                write_json(work / "candidates.json", [{"id": "fresh-replay", "x": 3}])
                return {"status": "replayed", "workspace": str(work), "source_sha256": pipeline["content_sha256"]}
            with patch.object(Campaign, "agent_call", agent), patch("kangti.campaign.methods.replay_exploration", replay):
                run = Campaign(root, root / "configs/pipeline-fixture.json").execute()
            self.assertEqual(read_json(run / "state.json")["status"], "completed")
            rows = read_json(run / "results.json")
            self.assertEqual([r["pass_rate"] for r in rows], [1.0, 1.0])
            self.assertEqual(rows[1]["pipeline"]["parent_sha256"], rows[0]["pipeline"]["content_sha256"])
            parent_status = read_json(inherited[0]["record"]["path"])
            self.assertEqual(parent_status["evaluation"]["candidates"][0]["id"], "fresh-replay")
            self.assertTrue(inherited[0]["pipeline_replay"]["workspace"].endswith("pipeline-execution/work"))

    def test_required_complete_batch_retries_incomplete_submission_before_next_round(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("configs", "prompts", "scripts", "tests/fixtures", "research/configs"):
                shutil.copytree(ROOT / directory, root / directory)
            cfg = load_config(root, root / "tests/fixtures/configs/smoke.json")[0]
            cfg.update(rounds=1, tasks_per_round=1, require_complete_evaluation=True)
            cfg["evaluator"][0] = sys.executable
            write_json(root / "configs/test.json", cfg)
            calls = []
            def agent(self, directory, prompt, schema, timeout, gpu=None):
                if "tasks" in schema["properties"]:
                    return {"rationale": "test", "tasks": [{"id": "one", "target_id": "quadratic",
                        "direction": "test", "parent_task_id": "", "prompt": "test"}]}, {}
                calls.append(directory)
                count = 1 if len(calls) == 1 else cfg["candidate_count"]
                write_json(Path(directory) / "work/candidates.json", [{"id": f"c{i}", "x": i} for i in range(count)])
                return {"status": "completed", "candidates_file": "candidates.json"}, {}
            with patch.object(Campaign, "agent_call", agent):
                run = Campaign(root, root / "configs/test.json").execute()
                self.assertEqual(read_json(run / "state.json")["status"], "failed")
                self.assertFalse((run / "round-000/summary.json").exists())
                Campaign(root, run_dir=run).execute()
                self.assertEqual(read_json(run / "state.json")["status"], "completed")
                self.assertEqual(len(calls), 2)

    def test_antibody_without_calculator_stops_before_agent_call(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("configs", "prompts", "tests/fixtures", "research/configs"):
                shutil.copytree(ROOT / directory, root / directory)
            cfg = load_config(root, root / "tests/fixtures/configs/smoke.json")[0]
            cfg.update(kind="antibody", evaluator=[])
            write_json(root / "configs/pending.json", cfg)
            with patch.object(Campaign, "agent_call") as call:
                run = Campaign(root, root / "configs/pending.json").execute()
                call.assert_not_called()
            self.assertEqual(read_json(run / "state.json")["status"], "failed")

    def test_runtime_failure_stops_and_resume_retries_only_failed_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("configs", "prompts", "scripts", "tests/fixtures", "research/configs"):
                shutil.copytree(ROOT / directory, root / directory)
            cfg = load_config(root, root / "tests/fixtures/configs/smoke.json")[0]
            cfg.update(rounds=1)
            cfg["evaluator"][0] = sys.executable
            write_json(root / "tests/fixtures/configs/smoke.json", cfg)
            counts = {"planner": 0, "branch-0": 0, "branch-1": 0}
            def fake_codex(self, directory, prompt, schema, timeout, gpu=None):
                if "tasks" in schema["properties"]:
                    counts["planner"] += 1
                    return {"rationale": "test", "tasks": [
                        {"id": f"branch-{i}", "target_id": "quadratic", "direction": "baseline",
                         "parent_task_id": "", "prompt": "generate"} for i in range(2)]}, {}
                task_id = Path(directory).parent.name
                counts[task_id] += 1
                if task_id == "branch-0" and counts[task_id] == 1:
                    raise RuntimeError("provider unavailable")
                write_json(Path(directory) / "work/candidates.json",
                           [{"id": f"c{i}", "x": i} for i in range(10)])
                return {"status": "completed", "summary": "fixture", "workflow": "fixture",
                        "candidates_file": "candidates.json", "blockers": []}, {}
            with patch.object(Campaign, "agent_call", fake_codex):
                run = Campaign(root, root / "tests/fixtures/configs/smoke.json").execute()
                self.assertEqual(read_json(run / "state.json")["status"], "failed")
                self.assertFalse((run / "round-000/summary.json").exists())
                Campaign(root, run_dir=run).execute()
                self.assertEqual(read_json(run / "state.json")["status"], "completed")
            self.assertEqual(counts, {"planner": 1, "branch-0": 2, "branch-1": 1})
            self.assertTrue((run / "round-000/tasks/branch-0/attempt-02").is_dir())

    def test_two_rounds_independent_evaluation_feedback_and_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("configs", "prompts", "scripts", "tests/fixtures", "research/configs"):
                shutil.copytree(ROOT / directory, root / directory)
            cfg = load_config(root, root / "tests/fixtures/configs/smoke.json")[0]
            cfg["evaluator"][0] = sys.executable
            write_json(root / "tests/fixtures/configs/smoke.json", cfg)
            calls, prompts = [], []
            mutex = threading.Lock()

            def fake_codex(self, directory, prompt, schema, timeout, gpu=None):
                with mutex:
                    calls.append(str(directory))
                    prompts.append(prompt)
                directory = Path(directory)
                work = directory / "work"
                work.mkdir(parents=True, exist_ok=True)
                is_second = "round-001" in str(directory)
                if "tasks" in schema["properties"]:
                    return {"rationale": "use measured failures", "tasks": [
                        {"id": f"branch-{i}", "target_id": "quadratic", "direction": "refine" if is_second else "baseline",
                         "parent_task_id": f"branch-{i}" if is_second else "", "prompt": "produce candidates"}
                        for i in range(2)]}, {}
                values = [3 + i / 1000 if is_second else i for i in range(10)]
                write_json(work / "candidates.json", [{"id": f"c{i}", "x": x} for i, x in enumerate(values)])
                return {"status": "completed", "summary": "fixture", "workflow": "fixture", "candidates_file": "candidates.json", "blockers": []}, {}

            with patch.object(Campaign, "agent_call", fake_codex):
                run = Campaign(root, root / "tests/fixtures/configs/smoke.json").execute()
                self.assertEqual(read_json(run / "state.json")["status"], "completed")
                results = read_json(run / "results.json")
                self.assertEqual([r["pass_rate"] for r in results], [0.1, 0.1, 1.0, 1.0])
                self.assertFalse(any(r["training_eligible"] for r in results))
                self.assertTrue(any('"pass_rate": 0.1' in p for p in prompts))
                self.assertEqual(len(set(r["workspace"] for r in results)), 4)
                events = [json.loads(line) for line in (run / "events.jsonl").read_text().splitlines()]
                self.assertEqual(sum(e["event"] == "task_finished" for e in events), 4)
                self.assertEqual(events[-1]["event"], "campaign_finished")
                self.assertTrue((run / "config-sources.json").exists())
                count = len(calls)
                Campaign(root, run_dir=run).execute()
                self.assertEqual(len(calls), count)

    def test_missing_calculator_keeps_status_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("configs", "prompts", "tests/fixtures", "research/configs"):
                shutil.copytree(ROOT / directory, root / directory)
            cfg = load_config(root, root / "tests/fixtures/configs/smoke.json")[0]
            cfg.update(evaluator=[], rounds=1, tasks_per_round=1)
            write_json(root / "tests/fixtures/configs/smoke.json", cfg)

            def fake_codex(self, directory, prompt, schema, timeout, gpu=None):
                if "tasks" in schema["properties"]:
                    return {"rationale": "test", "tasks": [{"id": "one", "target_id": "quadratic", "direction": "test", "parent_task_id": "", "prompt": "test"}]}, {}
                work = Path(directory)/"work"
                write_json(work/"candidates.json", [{"id": "c1", "metrics": {"squared_error": 0}}])
                return {"status": "completed", "summary": "test", "workflow": "test", "candidates_file": "candidates.json", "blockers": []}, {}

            with patch.object(Campaign, "agent_call", fake_codex):
                run = Campaign(root, root / "tests/fixtures/configs/smoke.json").execute()
                row = read_json(run / "results.json")[0]
                self.assertEqual(row["status"], "awaiting_evaluator")
                self.assertIsNone(row["pass_rate"])


if __name__ == "__main__":
    unittest.main()
