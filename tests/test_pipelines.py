import json
from pathlib import Path
import tempfile
import unittest

from kangti.io import digest, write_json
from kangti.campaign.methods import snapshot_pipeline
from kangti.scoring.protocol import verify_reward_lock
from kangti.records.trajectories import collect_native


class NativeTrajectoryTests(unittest.TestCase):
    def test_fork_with_embedded_ancestor_metadata_belongs_to_first_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); raw = root / "codex-sessions/rollout-child.jsonl"
            raw.parent.mkdir()
            raw.write_text("\n".join(json.dumps({"type": "session_meta", "payload": {"id": sid}})
                                     for sid in ["child", "parent"]) + "\n")
            self.assertEqual(collect_native(root, "parent")["status"], "missing_or_incomplete")
            self.assertEqual(collect_native(root, "child")["status"], "captured")

    def test_actual_native_roles_and_tool_pairs_are_exported_without_fabricating_messages(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "codex-sessions/2026/09/29/rollout-fixture.jsonl"
            raw.parent.mkdir(parents=True)
            events = [{"type": "session_meta", "payload": {"id": "fixture-thread"}},
                {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "fixture request"}]}},
                {"type": "response_item", "payload": {"type": "function_call", "name": "exec_command", "call_id": "c1", "arguments": "fixture command"}},
                {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "c1", "output": "fixture output"}},
                {"type": "response_item", "payload": {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "fixture answer"}]}},
                {"type": "compacted", "payload": {"message": "fixture compaction"}}]
            raw.write_text("".join(json.dumps(e) + "\n" for e in events))
            original = raw.read_bytes()
            manifest = collect_native(root, "fixture-thread")
            rows = [json.loads(line) for line in (root / "conversation.jsonl").read_text().splitlines()]
            self.assertEqual([r["role"] for r in rows], ["user", "assistant", "tool", "assistant"])
            self.assertEqual(rows[1]["call_id"], rows[2]["call_id"])
            self.assertEqual(rows[2]["source_line"], 4)
            self.assertEqual(manifest["compaction_events"], 1)
            self.assertEqual(raw.read_bytes(), original)
            self.assertEqual(manifest["status"], "captured")
            self.assertEqual(collect_native(root, "different-thread")["status"], "missing_or_incomplete")

    def test_partial_native_log_is_reported_not_silently_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "codex-sessions/rollout-fixture.jsonl"
            path.parent.mkdir()
            path.write_text(json.dumps({"type": "session_meta", "payload": {"id": "fixture"}}) + '\n{"partial":')
            result = collect_native(tmp, "fixture")
            self.assertEqual(result["status"], "missing_or_incomplete")
            self.assertEqual(result["malformed_lines"][0]["line"], 2)


class PipelineArtifactTests(unittest.TestCase):
    def test_command_entrypoint_is_rejected_with_filename_guidance_before_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"; work.mkdir()
            (work / "workflow.py").write_text("# fixture\n")
            write_json(work / "parameters.json", {})
            spec = {"schema_version": 1, "name": "fixture", "version": "1", "method": "fixture",
                    "change_summary": "fixture", "entrypoint": "python3 workflow.py --task task.json",
                    "parameters": "parameters.json", "files": ["workflow.py", "parameters.json"]}
            write_json(work / "pipeline.json", spec)
            with self.assertRaisesRegex(ValueError, '"workflow.py", not a shell command'):
                snapshot_pipeline(work, "pipeline.json", root / "bundle")
            self.assertFalse((root / "bundle").exists())

    def test_parent_link_requires_source_or_parameter_change_and_freezes_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"; work.mkdir()
            (work / "workflow.py").write_text("print('fixture')\n")
            write_json(work / "parameters.json", {"fixture": 1})
            spec = {"schema_version": 1, "name": "fixture", "version": "v1", "method": "fixture",
                    "change_summary": "initial fixture", "parent_sha256": "", "entrypoint": "workflow.py",
                    "parameters": "parameters.json", "files": ["workflow.py", "parameters.json"]}
            write_json(work / "pipeline.json", spec)
            parent = snapshot_pipeline(work, "pipeline.json", root / "first")
            spec.update(version="v2", change_summary="only metadata", parent_sha256=parent["content_sha256"])
            write_json(work / "pipeline.json", spec)
            with self.assertRaisesRegex(ValueError, "change workflow"):
                snapshot_pipeline(work, "pipeline.json", root / "unchanged", parent)
            write_json(work / "parameters.json", {"fixture": 2})
            child = snapshot_pipeline(work, "pipeline.json", root / "second", parent)
            self.assertNotEqual(child["content_sha256"], parent["content_sha256"])
            self.assertEqual(json.loads((root / "first/parameters.json").read_text()), {"fixture": 1})
            spec["files"].append("../private.txt")
            write_json(work / "pipeline.json", spec)
            with self.assertRaises(ValueError):
                snapshot_pipeline(work, "pipeline.json", root / "escape", parent)

    def test_reward_lock_detects_protocol_and_implementation_drift(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); source = root / "calculator.py"; source.write_text("original")
            reward, calculator = {"version": "fixture"}, {"seed": 1}
            cfg = {"calculator": calculator, "reward_lock": {"reward_sha256": digest(reward),
                "calculator_sha256": digest(calculator), "files": {"calculator.py": hashlib.sha256(source.read_bytes()).hexdigest()}}}
            verify_reward_lock(root, cfg, reward)
            with self.assertRaises(ValueError):
                verify_reward_lock(root, cfg, {"version": "changed"})
            source.write_text("modified")
            with self.assertRaisesRegex(ValueError, "implementation changed"):
                verify_reward_lock(root, cfg, reward)
