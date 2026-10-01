"""Engineering fixtures only; these tests do not establish biological efficacy."""
import json
import argparse
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from kangti.agents.codex import CodexBackend
from kangti.campaign.config import load_config
from kangti.scoring.metrics.numbering import mapping
from kangti.campaign.experience import remember, retrieve
from kangti.campaign.tasks import collect_task_evidence
from kangti.records.evidence import summarize_task, write_run_index
from kangti.io import digest, read_json, write_json
from kangti.campaign.engine import Campaign
from kangti.campaign.planning import Planner, validate_plan
from kangti.tools.cli import dispatch, budget_status

ROOT = Path(__file__).resolve().parents[1]


class ExplorationTests(unittest.TestCase):
    def test_planner_can_read_selected_original_workspaces(self):
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            run = root / "runs/current"
            round_dir = run / "round-001"
            previous = [{"task_id": "previous", "target_id": "target",
                         "workspace": str(run / "round-000/tasks/previous/work")}]
            experiences = [{"workspace": str(root / "runs/old/work"),
                            "experience_record": str(root / "shared/experience/selected.json")}]
            cfg = {"kind": "antibody", "targets": [{"id": "target"}], "tasks_per_round": 2,
                   "candidate_count": 1, "timeout_seconds": 600, "exploration": {"memory_limit": 6}}
            def call(directory, prompt, schema, timeout):
                properties = schema["properties"]["tasks"]["items"]["properties"]
                self.assertEqual(properties["parent_task_id"]["enum"], ["", "previous"])
                self.assertNotIn("enum", properties["id"])
                self.assertNotIn("enum", properties["prompt"])
                paths = read_json(directory / "input-index.json")["read_only_paths"]
                self.assertIn(previous[0]["workspace"], paths)
                self.assertIn(experiences[0]["workspace"], paths)
                self.assertIn(experiences[0]["experience_record"], paths)
                self.assertNotIn(str(root / "runs"), paths)
                return {"tasks": []}, {}
            Planner(run, cfg, {}, "worker", "planner", Mock(), call, lambda: 600).run(
                round_dir, previous, experiences)

    def test_experience_retrieval_is_a_path_index_and_run_index_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            work = root / "runs/one/round-000/tasks/fixture/attempt-01/work"
            work.mkdir(parents=True)
            (work / "hypotheses.md").write_text("very detailed research note\n" * 1000)
            write_json(work.parent / "evaluation/reward-report.json",
                       {"complete_batch": True, "pass_rate": 0, "candidates": []})
            status = {"workspace": str(work), "task_id": "fixture", "attempt": 1,
                      "target_id": "target", "status": "evaluated",
                      "evaluation": {"reward_version": "v1", "pass_rate": 0,
                          "expected_count": 1, "evaluated_count": 1,
                          "passed_count": 0, "complete_batch": True}}
            summary = summarize_task(status)
            self.assertNotIn("inner_calls", summary)
            self.assertNotIn("text", summary["research_notes"])
            remember(root, root / "runs/one", "round-000", status, "reward", summary)
            result = retrieve(root, {"target"}, "reward")
            self.assertEqual(len(result), 1)
            self.assertNotIn("inner_calls", result[0])
            self.assertNotIn("text", result[0]["research_notes"])
            stored = next((root / "shared/experience").glob("*.json"))
            self.assertLess(stored.stat().st_size, 5000)

            run = root / "runs/indexed"
            (run / "round-000/planner/attempt-01/control").mkdir(parents=True)
            for attempt in ("attempt-01", "attempt-02"):
                (run / "round-000/tasks/fixture" / attempt / "control").mkdir(parents=True)
                write_json(run / "round-000/tasks/fixture" / attempt / "control/process.json",
                           {"status": "failed" if attempt == "attempt-01" else "completed"})
            write_json(run / "round-000/tasks/fixture/status.json", {
                "task_id": "fixture", "status": "evaluated", "attempt": 2,
                "workspace": str(run / "round-000/tasks/fixture/attempt-02/work"),
                "evaluation": {"pass_rate": 1.0, "complete_batch": True}})
            write_json(run / "state.json", {"status": "completed"})
            write_json(run / "round-000/planner/attempt-01/control/process.json", {"role": "planner"})
            write_run_index(run)
            first = (run / "index.md").read_bytes()
            write_run_index(run)
            self.assertEqual(first, (run / "index.md").read_bytes())
            index = read_json(run / "run-index.json")
            self.assertEqual(index["planners"][0]["round"], "round-000")
            attempts = index["tasks"][0]["attempts"]
            self.assertEqual([row["attempt"] for row in attempts], ["attempt-01", "attempt-02"])
            self.assertFalse(attempts[0]["latest"])
            self.assertTrue(attempts[1]["latest"])
            self.assertIn("stdin.txt", (run / "index.md").read_text())
            self.assertIn("attempt-01 preserved", (run / "index.md").read_text())

    def test_timeout_keeps_measured_feedback_cost_and_unsubmitted_method_in_memory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            attempt = root / "runs/fixture/attempt"
            work = attempt / "work"
            write_json(work / "task.json", {"parent": None})
            (work / "workflow.py").write_text("# non-biological test fixture\n")
            write_json(work / "parameters.json", {"fixture": True})
            write_json(work / "pipeline.json", {"schema_version": 1, "name": "fixture", "version": "1",
                "method": "fixture", "change_summary": "interrupted fixture", "entrypoint": "workflow.py",
                "parameters": "parameters.json", "files": ["workflow.py", "parameters.json"]})
            output = work / "tools/complete"
            write_json(output / "reward-report.json", {"pass_rate": 0, "complete_batch": True, "candidates": [
                {"id": "fixture", "status": "fail", "failed_rules": ["fixture_rule"],
                 "unavailable_rules": [], "checks": {"fixture_rule": {"value": 5}}}]})
            event = {"tool": "reward", "status": "completed", "output": str(output), "elapsed_seconds": 2}
            write_json(output / "call.json", event)
            (work / "tool-events.jsonl").write_text(json.dumps(event) + "\n")
            write_json(work / "tools/interrupted/call.json", {"tool": "reward", "status": "running",
                "output": str(work / "tools/interrupted")})
            write_json(attempt / "control/process.json", {"status": "timeout", "elapsed_seconds": 10,
                "usage": {"input_tokens": 20}, "usage_complete": False, "usage_source": "last_native_token_count"})
            status = {"task_id": "fixture", "target_id": "fixture", "attempt": 1, "workspace": str(work),
                      "status": "runtime_failed", "error": "fixture timeout"}
            collect_task_evidence(attempt, status)
            self.assertEqual([c["status"] for c in status["inner_calls"]], ["completed", "interrupted"])
            self.assertTrue(status["pipeline_unsubmitted"])
            self.assertNotIn("evaluation", status)
            remember(root, root / "runs/fixture", "round-000", status, "reward", summarize_task(status))
            entry = retrieve(root, {"fixture"}, "reward")[0]
            self.assertNotIn("inner_calls", entry)
            self.assertIn("evidence_sha256", read_json(next((root / "shared/experience").glob("*.json"))))
            self.assertFalse(entry["cost"]["usage_complete"])
            self.assertFalse(entry["final_metrics_are_host_recomputed"])
            write_json(output / "reward-report.json", {"altered": True})
            self.assertEqual(retrieve(root, {"fixture"}, "reward"), [])

    def test_submission_reserve_blocks_new_gpu_work_without_spending_call_budget(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp).resolve()
            context = {"workspace": str(work), "reward": {}, "max_gpu_calls": 8,
                       "toolbox": {"timeout_seconds": 3600},
                       "budget": {"deadline_unix": 150, "submission_reserve_seconds": 60}}
            write_json(work / "context.json", context)
            args = argparse.Namespace(tool="reward", context=str(work / "context.json"), output="blocked")
            with patch("kangti.tools.cli.time.time", return_value=100), patch("kangti.tools.cli.run_process") as run:
                self.assertEqual(budget_status(context)["remaining_seconds"], 50)
                self.assertEqual(dispatch(args), 1)
                run.assert_not_called()
            self.assertFalse((work / ".toolbox-budget.json").exists())
            self.assertIn("Submission reserve", read_json(work / "blocked/call.json")["error"])

    def test_new_direction_receives_readonly_previous_method_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for name in ("toolchain", "auth", "previous-bundle", "unrelated-work"):
                (root / name).mkdir()
            for name in ("auth/auth.json", "auth/config.toml"):
                (root / name).write_text("{}")
            (root / "entry-index.json").write_text("{}")
            directory = root / "attempt"
            write_json(directory / "work/task.json", {"target": {}, "parent": None,
                "previous_round": [{"pipeline": {"bundle_path": str(root / "previous-bundle")}}],
                "read_only_paths": [str(root / "entry-index.json")]})
            cfg = {"execution_backend": "docker", "docker": {"auth_dir": str(root / "auth")}}
            env = {k: str(root / "shared/cache") for k in ("HF_HOME", "TORCH_HOME", "XDG_CACHE_HOME")}
            def process(argv, work, control, timeout, **kwargs):
                mounts = [argv[i+1] for i, value in enumerate(argv) if value == "--mount"]
                self.assertIn(f"type=bind,src={root}/previous-bundle,dst={root}/previous-bundle,readonly", mounts)
                self.assertIn(f"type=bind,src={root}/entry-index.json,dst={root}/entry-index.json,readonly", mounts)
                self.assertFalse(any("unrelated-work" in m for m in mounts))
                write_json(work / ".kangti-final.json", {"status": "blocked"})
                (control / "stdout.jsonl").write_text("")
                return {"status": "completed"}
            with patch("kangti.agents.codex.run_process", process), patch("kangti.agents.codex.remove_container", return_value=True):
                CodexBackend(root, cfg, None, lambda: env).call(directory, "fixture", {"properties": {}}, 10)

    def test_invalid_reward_input_preserves_budget_and_skips_measurement_process(self):
        target = read_json(ROOT / "configs/targets/pdl1.json")["targets"][0]
        for case, message in (("missing-json", "No such file"), ("missing-structure", "structure_file is missing"),
                              ("bad-json", "Expecting"), ("not-array", "nonempty JSON array"),
                              ("bad-id", "Invalid identifier"), ("bad-sequence", "canonical VHH"),
                              ("mismatch", "coordinates do not match"), ("backbone", "Incomplete backbone")):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                work = Path(temp).resolve()
                shutil.copyfile(ROOT / target["structure_file"], work / "design.pdb")
                candidate = {"id": "candidate", "sequence": target["seed_binder_sequence"],
                             "structure_file": "design.pdb"}
                if case == "missing-structure":
                    candidate["structure_file"] = "build-missing/design.pdb"
                elif case == "bad-id":
                    candidate["id"] = "../bad"
                elif case == "bad-sequence":
                    candidate["sequence"] = "invalid"
                elif case == "mismatch":
                    candidate["sequence"] = "A" + candidate["sequence"][1:]
                elif case == "backbone":
                    pdb = work / "design.pdb"
                    pdb.write_text("\n".join(line for line in pdb.read_text().splitlines()
                        if not (line.startswith("ATOM") and line[12:16].strip() == "O")) + "\n")
                if case != "missing-json":
                    write_json(work / "candidates.json", candidate if case == "not-array" else [candidate])
                if case == "bad-json":
                    (work / "candidates.json").write_text("{broken")
                context = {"workspace": str(work), "target": target, "reward": {}, "max_gpu_calls": 8,
                           "toolbox": {"timeout_seconds": 60, "max_candidates_per_call": 1}}
                write_json(work / "context.json", context)
                write_json(work / ".toolbox-budget.json", {"gpu_calls": 2})
                args = argparse.Namespace(tool="reward", context=str(work / "context.json"),
                                          candidates="candidates.json", output="rejected")
                with patch("kangti.tools.cli.run_process") as run:
                    self.assertEqual(dispatch(args), 1)
                    run.assert_not_called()
                self.assertEqual(budget_status(context)["gpu_calls_used"], 2)
                call = read_json(work / "rejected/call.json")
                self.assertEqual(call["status"], "failed")
                self.assertIn(message, call["error"])
                self.assertEqual(json.loads((work / "tool-events.jsonl").read_text()), call)

    def test_valid_reward_input_charges_once_and_runtime_failure_is_not_refunded(self):
        target = read_json(ROOT / "configs/targets/pdl1.json")["targets"][0]
        for result in ("completed", "failed"):
            with self.subTest(result=result), tempfile.TemporaryDirectory() as temp:
                work = Path(temp).resolve()
                shutil.copyfile(ROOT / target["structure_file"], work / "design.pdb")
                write_json(work / "candidates.json", [{"id": "candidate", "sequence": target["seed_binder_sequence"],
                                                       "structure_file": "design.pdb"}])
                context = {"root": str(ROOT), "workspace": str(work), "target": target, "reward": {},
                           "max_gpu_calls": 8, "toolbox": {"timeout_seconds": 60, "max_candidates_per_call": 1,
                                                           "biology_python": sys.executable}}
                write_json(work / "context.json", context)
                write_json(work / ".toolbox-budget.json", {"gpu_calls": 2})
                def process(*args, **kwargs):
                    self.assertEqual(budget_status(context)["gpu_calls_used"], 3)
                    write_json(work / "result/result.json", {"complete_batch": True, "passed_count": 0})
                    return {"status": result}
                args = argparse.Namespace(tool="reward", context=str(work / "context.json"),
                                          candidates="candidates.json", output="result")
                with patch("kangti.tools.cli.run_process", side_effect=process) as run:
                    self.assertEqual(dispatch(args), 0 if result == "completed" else 1)
                    run.assert_called_once()
                self.assertEqual(budget_status(context)["gpu_calls_used"], 3)

    def test_numbering_uses_sequence_not_supplied_cdr_annotations(self):
        raw = read_json(ROOT / "data/pilots/pdl1-kn035/kn035-numbering.json")["KN035"]
        target = read_json(ROOT / "research/configs/targets/pdl1-kn035.json")["targets"][0]
        result = mapping(target["seed_binder_sequence"], raw)
        self.assertEqual(result["cdr_positions"], target["cdr_positions"])
        self.assertEqual(result["cdr3_positions"], target["cdr3_positions"])
        with self.assertRaisesRegex(ValueError, "complete submitted"):
            mapping(target["seed_binder_sequence"] + "A", raw)
        with self.assertRaisesRegex(ValueError, "heavy/VHH"):
            mapping(target["seed_binder_sequence"], raw | {"chain_type": "L"})

    def test_open_task_accepts_known_control_but_rejects_mismatched_coordinates(self):
        from kangti.scoring.measure import validate_design
        target = read_json(ROOT / "configs/targets/pdl1.json")["targets"][0]
        candidate = {"sequence": target["seed_binder_sequence"]}
        self.assertEqual(validate_design(candidate, target, ROOT / target["structure_file"]), [])
        candidate["sequence"] = "A" + candidate["sequence"][1:]
        with self.assertRaisesRegex(ValueError, "coordinates do not match"):
            validate_design(candidate, target, ROOT / target["structure_file"])

    def test_main_can_stop_or_allocate_unequal_budgets_but_cannot_exceed_cap(self):
        cfg = {"tasks_per_round": 2, "targets": [{"id": "test"}], "timeout_seconds": 10,
               "exploration": {"max_gpu_calls_per_task": 4}}
        self.assertEqual(validate_plan({"tasks": []}, cfg, []), {"tasks": []})
        task = {"id": "one", "target_id": "test", "prompt": "fixture", "direction": "fixture",
                "parent_task_id": "", "gpu_calls": 3, "timeout_seconds": 8}
        validate_plan({"tasks": [task]}, cfg, [])
        with self.assertRaisesRegex(ValueError, "budget"):
            validate_plan({"tasks": [task | {"gpu_calls": 5}]}, cfg, [])

    def test_memory_filters_reward_target_and_tampered_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            work = root / "runs/one/attempt/work"
            write_json(work.parent / "evaluation/reward-report.json", {"fixture": True})
            status = {"workspace": str(work), "task_id": "one", "attempt": 1, "target_id": "target"}
            remember(root, root / "runs/one", "round-000", status, "reward-a", {"status": "evaluated"})
            self.assertEqual(len(retrieve(root, {"target"}, "reward-a")), 1)
            self.assertEqual(retrieve(root, {"other"}, "reward-a"), [])
            self.assertEqual(retrieve(root, {"target"}, "reward-b"), [])
            self.assertEqual(retrieve(root, {"target"}, "reward-a", exclude_run=root / "runs/one"), [])
            write_json(work.parent / "evaluation/reward-report.json", {"tampered": True})
            self.assertEqual(retrieve(root, {"target"}, "reward-a"), [])

    def test_research_explanation_retrieved_with_hash_and_tampering_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            work = root / "runs/one/attempt/work"
            work.mkdir(parents=True)
            notes = work / "hypotheses.md"
            notes.write_text("Measured failure; next hypothesis is unvalidated.")
            status = {"workspace": str(work), "task_id": "one", "attempt": 1, "target_id": "target"}
            remember(root, root / "runs/one", "round-000", status, "reward", {"status": "evaluated"})
            result = retrieve(root, {"target"}, "reward")
            self.assertNotIn("text", result[0]["research_notes"])
            self.assertEqual(result[0]["research_notes"]["path"], str(notes))
            self.assertEqual(result[0]["research_notes"]["authority"], "agent_authored_research_note")
            notes.write_text("Changed after recording")
            self.assertEqual(retrieve(root, {"target"}, "reward"), [])

    def test_blocked_worker_declared_artifacts_are_validated_and_scored(self):
        for case, expected in (("valid", "evaluated"), ("invalid", "workflow_failed"),
                               ("absent", "worker_blocked")):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                for name in ("configs", "prompts", "scripts", "tests/fixtures", "research/configs"):
                    shutil.copytree(ROOT / name, root / name)
                cfg = load_config(root, "tests/fixtures/configs/smoke.json")[0]
                cfg.update(rounds=1, tasks_per_round=1, candidate_count=1,
                    require_complete_evaluation=True, execution_backend="docker", calculator={},
                    reward_lock={"reward_sha256": digest(read_json(root / cfg["reward_config"])),
                                 "calculator_sha256": digest({}), "files": {}},
                    toolbox={"description": {"notes": "fixture tools"}},
                    exploration={"max_gpu_calls_per_task": 2, "memory_limit": 3})
                cfg["evaluator"][0] = sys.executable
                write_json(root / "configs/test-blocked.json", cfg)

                def agent(campaign, directory, prompt, schema, timeout, gpu=None):
                    if "tasks" in schema["properties"]:
                        if directory.parent.parent.name == "round-000":
                            self.assertEqual(schema["properties"]["tasks"]["items"]["properties"]["parent_task_id"]["enum"], [""])
                        return {"rationale": "fixture", "tasks": [{"id": "branch",
                            "target_id": "quadratic", "direction": "fixture", "parent_task_id": "",
                            "prompt": "fixture", "gpu_calls": 2, "timeout_seconds": 10}]}, {}
                    work = Path(directory) / "work"
                    final = {"status": "blocked", "summary": "fixture search budget exhausted",
                             "blockers": ["No candidate passed"], "candidates_file": "", "pipeline_file": ""}
                    if case != "absent":
                        final.update(candidates_file="candidates.json", pipeline_file="pipeline.json")
                        (work / "workflow.py").write_text("# non-biological fixture\n")
                        write_json(work / "parameters.json", {"x": 0})
                        write_json(work / "pipeline.json", {"schema_version": 1,
                            "name": "fixture", "version": "1", "method": "fixture", "change_summary": "fixture",
                            "entrypoint": "workflow.py", "parameters": "parameters.json",
                            "files": ["workflow.py", "parameters.json"] if case == "valid" else []})
                        write_json(work / "candidates.json", [{"id": "fixture", "x": 0}])
                    return final, {}

                def replay(root, cfg, directory, pipeline, context, timeout, env, cancel, gpu):
                    work = Path(directory) / "work"
                    write_json(work / "candidates.json", [{"id": "fixture", "x": 0}])
                    return {"status": "replayed", "workspace": str(work)}

                with patch.object(Campaign, "agent_call", agent), patch(
                        "kangti.campaign.methods.replay_exploration", side_effect=replay) as replay_call:
                    run = Campaign(root, "configs/test-blocked.json").execute()
                status = read_json(run / "round-000/tasks/branch/status.json")
                self.assertEqual(status["status"], expected)
                self.assertEqual(status["answer"]["status"], "blocked")
                if case == "valid":
                    replay_call.assert_called_once()
                    self.assertTrue(status["submission_from_blocked_worker"])
                    self.assertTrue(status["evaluation"]["complete_batch"])
                    self.assertEqual(status["evaluation"]["pass_rate"], 0)
                else:
                    replay_call.assert_not_called()
                    self.assertNotIn("evaluation", status)

    def test_cross_run_retrieval_and_independent_final_scoring(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for name in ("configs", "prompts", "scripts", "tests/fixtures", "research/configs", "docs"):
                shutil.copytree(ROOT / name, root / name)
            cfg = load_config(root, "tests/fixtures/configs/smoke.json")[0]
            reward = read_json(root / cfg["reward_config"])
            cfg.update(rounds=2, tasks_per_round=1, candidate_count=1, execution_backend="docker", require_complete_evaluation=True,
                calculator={}, reward_lock={"reward_sha256": digest(reward), "calculator_sha256": digest({}), "files": {}},
                toolbox={"description": {"notes": "fixture tools"}}, exploration={"max_gpu_calls_per_task": 2, "memory_limit": 3})
            cfg["evaluator"][0] = sys.executable
            write_json(root / "configs/test-exploration.json", cfg)
            seen = []
            worker_seen = []
            def agent(campaign, directory, prompt, schema, timeout, gpu=None):
                if "tasks" in schema["properties"]:
                    seen.append(prompt)
                    return {"rationale": "fixture", "tasks": [{"id": "branch", "target_id": "quadratic",
                        "direction": "fixture", "parent_task_id": "", "prompt": "fixture",
                        "gpu_calls": 2, "timeout_seconds": 10}]}, {}
                worker_seen.append(prompt)
                work = Path(directory) / "work"
                context = read_json(work / "task.json")
                self.assertIsNone(context["parent"])
                interface = root / "docs/agent-interface.md"
                self.assertEqual(context["interface_path"], str(interface))
                self.assertIn(str(interface), context["read_only_paths"])
                self.assertIn(str(interface), prompt)
                self.assertNotIn(interface.read_text(), prompt)
                if "round-000" in str(directory):
                    self.assertIsNone(context["previous_round_index"])
                    return {"status": "blocked", "summary": "fixture method has no valid construct",
                            "blockers": ["fixture scientific limitation"]}, {}
                self.assertTrue(context["previous_round_index"])
                previous_status = read_json(Path(context["previous_round_index"]).parent / "tasks/branch/status.json")
                self.assertIn("fixture scientific limitation", previous_status["answer"]["blockers"])
                (work / "workflow.py").write_text("print('fixture, not a real biology run')\n")
                write_json(work / "parameters.json", {"x": 3})
                write_json(work / "pipeline.json", {"schema_version": 1, "name": "fixture-method", "version": "1",
                    "method": "fixture-method", "change_summary": "fixture", "entrypoint": "workflow.py",
                    "parameters": "parameters.json", "files": ["workflow.py", "parameters.json"]})
                write_json(work / "candidates.json", [{"id": "fixture", "x": 3, "metrics": {"squared_error": 999}}])
                return {"status": "completed", "summary": "fixture-method", "workflow": "fixture",
                    "pipeline_file": "pipeline.json", "candidates_file": "candidates.json", "blockers": []}, {}
            def replay(root, cfg, directory, pipeline, context, timeout, env, cancel, gpu):
                work = Path(directory) / "work"
                write_json(work / "candidates.json", [{"id": "fixture", "x": 3}])
                return {"status": "replayed", "workspace": str(work)}
            with patch.object(Campaign, "agent_call", agent), patch("kangti.campaign.methods.replay_exploration", replay):
                first = Campaign(root, "configs/test-exploration.json").execute()
                second = Campaign(root, "configs/test-exploration.json").execute()
            self.assertEqual(read_json(second / "state.json")["status"], "completed")
            self.assertEqual(read_json(first / "results.json")[0]["status"], "worker_blocked")
            self.assertEqual(read_json(first / "results.json")[-1]["pass_rate"], 1)
            memory = read_json(second / "round-000/retrieved-experiences.json")
            self.assertEqual(len(memory), 2)
            self.assertTrue(any(e["final_metrics_are_host_recomputed"] for e in memory))
            self.assertIn("retrieved-experiences.json", seen[2])
            self.assertNotIn("candidate_feedback", seen[2])
            self.assertIn("experience_index", worker_seen[-1])
            self.assertNotIn("inner_calls", worker_seen[-1])


if __name__ == "__main__":
    unittest.main()
