"""The SFT export turns one subagent session into one keyed sample."""
import json
from pathlib import Path
import tempfile
import unittest

import sft_export


def session_file(path, thread, parent=None, task="路线 A 姿态锚定生成式重设计", followup="", finish=True):
    events = [{"type": "session_meta", "payload": {
        "id": thread, "parent_thread_id": parent, "base_instructions": {"text": "SYS-PROMPT"}}}]
    events.append({"type": "event_msg", "payload": {"type": "task_started"}})
    events.append({"type": "response_item", "payload": {"type": "message", "role": "developer",
                  "content": [{"type": "input_text", "text": "DEV"}]}})
    events.append({"type": "response_item", "payload": {"type": "message", "role": "user",
                  "content": [{"type": "input_text", "text": "<environment_context><cwd>/x</cwd></environment_context>"}]}})
    if parent is not None:
        events.append({"type": "response_item", "payload": {"type": "message", "role": "user",
                      "content": [{"type": "input_text", "text": task}]}})
    if followup:
        events.append({"type": "response_item", "payload": {"type": "message", "role": "user",
                      "content": [{"type": "input_text", "text": followup}]}})
    events.append({"type": "response_item", "payload": {"type": "reasoning", "summary": [],
                  "content": [{"type": "reasoning_text", "text": "thinking..."}]}})
    events.append({"type": "response_item", "payload": {"type": "function_call", "name": "exec_command",
                  "call_id": thread + "-c1", "arguments": json.dumps({"cmd": "ls"})}})
    events.append({"type": "response_item", "payload": {"type": "function_call_output",
                  "call_id": thread + "-c1", "output": "file.txt"}})
    events.append({"type": "response_item", "payload": {"type": "message", "role": "assistant",
                  "content": [{"type": "output_text", "text": "done"}]}})
    if finish:
        events.append({"type": "event_msg", "payload": {"type": "task_complete"}})
    path.write_text("\n".join(json.dumps(e) for e in events) + "\n")
    return path


def make_run(root, name, sessions):
    run = Path(root) / name
    (run / "sessions").mkdir(parents=True)
    (run / "run.json").write_text(json.dumps({"label": "wave1", "site": "pdl1-vhh-exploration",
                                              "target": "pdl1", "status": "completed"}))
    for spec in sessions:
        session_file(run / "sessions" / (spec["thread"] + ".jsonl"), **spec)
    return run


class FoldTests(unittest.TestCase):
    def test_reasoning_and_tools_fold_into_one_assistant_turn(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = session_file(Path(tmp) / "child.jsonl", "child", parent="parent")
            meta, items = sft_export.read_session(path)
            messages = sft_export.build_messages(meta, items)
            roles = [m["role"] for m in messages]
            self.assertEqual(roles, ["system", "system", "user", "user", "assistant", "tool", "assistant"])
            turn = messages[4]
            self.assertEqual(turn["reasoning_content"], "thinking...")
            self.assertEqual(turn["tool_calls"][0]["function"]["name"], "exec_command")
            self.assertEqual(turn["tool_calls"][0]["function"]["arguments"], {"cmd": "ls"})
            self.assertEqual(messages[5]["tool_call_id"], "child-c1")
            self.assertEqual(messages[6]["content"], "done")


class ExportTests(unittest.TestCase):
    def test_one_sample_per_direction_and_truncated_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_run(tmp, "r1", [
                {"thread": "main1", "parent": None},
                {"thread": "a1", "parent": "main1", "task": "路线 A 姿态锚定"},
                {"thread": "b1", "parent": "main1", "task": "路线 B 自由生成"},
                {"thread": "t1", "parent": "main1", "task": "路线 C", "finish": False}])
            make_run(tmp, "r2", [
                {"thread": "main2", "parent": None},
                {"thread": "a2", "parent": "main2", "task": "路线 A 姿态锚定"},
                {"thread": "b2", "parent": "main2", "task": "路线 B 自由生成"}])
            manifest = sft_export.export(tmp, Path(tmp) / "out", labels=["wave1"])
            self.assertEqual(manifest["sessions_seen"], 5)
            self.assertEqual(manifest["kept"], 2)
            self.assertEqual(manifest["dropped_duplicate"], 2)
            self.assertEqual(manifest["dropped_truncated"], 1)
            self.assertEqual(manifest["with_reasoning"], 2)
            self.assertEqual(manifest["tools"], ["exec_command"])
            lines = (Path(tmp) / "out" / "samples.jsonl").read_text().strip().splitlines()
            self.assertEqual(len(lines), 2)
            self.assertIn("tools", json.loads(lines[0]))

    def test_label_filter_and_dedup_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_run(tmp, "r1", [{"thread": "main1", "parent": None},
                                 {"thread": "a1", "parent": "main1", "task": "same"}])
            other = make_run(tmp, "r2", [{"thread": "main2", "parent": None},
                                         {"thread": "a2", "parent": "main2", "task": "same"}])
            record = json.loads((other / "run.json").read_text())
            record["label"] = "other"
            (other / "run.json").write_text(json.dumps(record))
            manifest = sft_export.export(tmp, Path(tmp) / "out", labels=["wave1"], dedup="none")
            self.assertEqual(manifest["runs_scanned"], 1)
            self.assertEqual(manifest["kept"], 1)

    def test_followups_do_not_split_the_problem_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_run(tmp, "r1", [{"thread": "main1", "parent": None},
                                 {"thread": "a1", "parent": "main1", "task": "路线 A"}])
            make_run(tmp, "r2", [{"thread": "main2", "parent": None},
                                 {"thread": "a2", "parent": "main2", "task": "路线 A",
                                  "followup": "收尾指令：21:45 前停止起新批次"}])
            manifest = sft_export.export(tmp, Path(tmp) / "out", labels=["wave1"])
            self.assertEqual(manifest["kept"], 1)
            self.assertEqual(manifest["dropped_duplicate"], 1)


if __name__ == "__main__":
    unittest.main()
