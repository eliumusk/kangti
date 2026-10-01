"""Accounting fixtures only; these do not simulate biological validation."""
from pathlib import Path
import json
import tempfile
import unittest

from kangti.io import write_json, read_json
from kangti.records.inputs import file_hash
from kangti.records.report import inner_rewards, process_cost, report
from kangti.records.trajectories import collect_native


class ReportAccountingTests(unittest.TestCase):
    def test_unindexed_nested_rollout_prevents_complete_trace_and_cost_claims(self):
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)
            write_json(run / "code-manifest.json", {"commit": "fixture", "files": {}})
            write_json(run / "state.json", {"status": "completed"})
            control = run / "round-000/planner/attempt-01/control"
            write_json(control / "process.json", {"role": "planner", "thread_id": "root",
                "status": "completed", "usage": {"input_tokens": 30}})
            raw = control / "codex-sessions/rollout-root.jsonl"
            raw.parent.mkdir()
            raw.write_text(json.dumps({"type": "session_meta", "payload": {"id": "root"}}) + "\n")
            collect_native(control, "root")
            self.assertTrue(report(run)["agent_token_usage_complete"])
            child = raw.parent / "rollout-child.jsonl"
            child.write_text(json.dumps({"type": "session_meta", "payload": {"id": "child"}}) + "\n")
            # Old collector wrongly attributed fork files containing ancestor
            # metadata to the root; a hash entry alone is not session coverage.
            manifest = read_json(control / "trajectory-manifest.json")
            manifest["files"].append({"path": str(child.relative_to(control)), "sha256": file_hash(child)})
            write_json(control / "trajectory-manifest.json", manifest)
            value = report(run)
            self.assertEqual(len(value["unindexed_native_files"]), 1)
            self.assertFalse(value["checks"]["native_sessions_intact"])
            self.assertFalse(value["agent_token_usage_complete"])
            self.assertEqual(value["agent_token_usage"], {"input_tokens": 30})

    def test_interrupted_worker_keeps_finished_reward_in_portable_mirror(self):
        with tempfile.TemporaryDirectory() as temp:
            attempt = Path(temp)
            work = attempt / "work"
            output = work / "tools/finished"
            output.mkdir(parents=True)
            write_json(output / "reward-report.json", {"complete_batch": True, "pass_rate": 0, "candidates": []})
            calls = [{"tool": "reward", "status": status, "output": "/server/work/tools/" + name}
                     for status, name in (("completed", "finished"), ("running", "unfinished"))]
            (work / "tool-events.jsonl").write_text("\n".join(json.dumps(c) for c in calls))
            status = {"status": "runtime_failed", "workspace": "/server/work"}
            recovered = inner_rewards(status, attempt)
            self.assertEqual(len(recovered), 1)
            self.assertEqual(recovered[0]["output"], "/server/work/tools/finished")
            status["inner_calls"] = calls
            self.assertEqual(inner_rewards(status, attempt), recovered)

    def test_reward_evidence_cannot_escape_mirror(self):
        with tempfile.TemporaryDirectory() as temp:
            status = {"workspace": "/server/work", "inner_calls": [{"tool": "reward", "status": "completed",
                       "output": "/server/work/../other"}]}
            with self.assertRaisesRegex(ValueError, "left the worker workspace"):
                inner_rewards(status, Path(temp))

    def test_timeout_uses_last_cumulative_counter_and_marks_cost_partial(self):
        with tempfile.TemporaryDirectory() as temp:
            control = Path(temp)
            process = control / "process.json"
            write_json(process, {"status": "timeout", "usage": {}, "elapsed_seconds": 10})
            native = control / "codex-sessions"
            native.mkdir()
            counts = [{"timestamp": str(n), "type": "event_msg", "payload": {"type": "token_count",
                       "info": {"total_token_usage": {"input_tokens": n * 10, "total_tokens": n * 10}}}}
                      for n in (1, 2)]
            (native / "rollout.jsonl").write_text("\n".join(json.dumps(c) for c in counts) + '\n{"truncated":')
            cost = process_cost(process)
            self.assertEqual(cost["usage"], {"input_tokens": 20})
            self.assertEqual(cost["usage_source"], "last_native_token_count")
            self.assertFalse(cost["usage_complete"])
            write_json(process, {"status": "completed", "usage": {"input_tokens": 30}})
            self.assertEqual(process_cost(process)["usage"], {"input_tokens": 30})
            self.assertTrue(process_cost(process)["usage_complete"])
