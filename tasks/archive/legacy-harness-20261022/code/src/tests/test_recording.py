import json
from pathlib import Path
import tempfile
import unittest

from recording import index_sessions


class RecordingTests(unittest.TestCase):
    def test_forked_parent_metadata_and_unfinished_turn_do_not_replace_child(self):
        events = [
            {"type": "session_meta", "payload": {"id": "child", "agent_path": "/root/child",
             "parent_thread_id": "parent", "subagent_history_start_ordinal": 4}},
            {"type": "session_meta", "payload": {"id": "parent"}},
            {"type": "event_msg", "payload": {"type": "task_started"}},
            {"type": "response_item", "payload": {"type": "function_call", "call_id": "parent-pending"}},
            {"type": "event_msg", "payload": {"type": "task_started"}},
            {"type": "event_msg", "payload": {"type": "task_complete"}}]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "child.jsonl").write_text("\n".join(json.dumps(e) for e in events))
            (root / "parent.jsonl").write_text(json.dumps(events[1]))
            records = {r["id"]: r for r in index_sessions(root)}
            self.assertEqual(records["child"]["agent_path"], "/root/child")
            self.assertEqual(records["child"]["turns_started"], 1)
            self.assertEqual(records["child"]["calls"], 0)
            self.assertFalse(records["child"]["incomplete"])

    def test_shared_session_id_keeps_children_followups_and_compaction_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw_files = {}
            for thread, parent, turns in (("parent", None, 1), ("child", "parent", 2)):
                events = [{"type": "session_meta", "payload": {"id": thread, "session_id": "shared",
                           "parent_thread_id": parent, "agent_path": "/root" if parent is None else "/root/child"}}]
                for turn in range(turns):
                    events.extend([
                        {"type": "event_msg", "payload": {"type": "task_started"}},
                        {"type": "response_item", "payload": {"type": "function_call", "call_id": str(turn)}},
                        {"type": "compacted", "payload": {"replacement_history": [{"opaque": "keep everything"}]}},
                        {"type": "response_item", "payload": {"type": "function_call_output", "call_id": str(turn)}},
                        {"type": "event_msg", "payload": {"type": "task_complete"}}])
                path = root / (thread + ".jsonl")
                path.write_text("\n".join(json.dumps(e) for e in events) + "\n")
                raw_files[path] = path.read_bytes()
            records = {r["id"]: r for r in index_sessions(root)}
            self.assertEqual(set(records), {"parent", "child"})
            self.assertEqual(records["child"]["turns_completed"], 2)
            self.assertEqual(records["child"]["compactions"], 2)
            self.assertFalse(any(r["incomplete"] for r in records.values()))
            self.assertTrue(all(p.read_bytes() == raw for p, raw in raw_files.items()))

    def test_interrupted_tail_and_orphan_are_retained_as_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "child.jsonl"
            path.write_text(json.dumps({"type": "session_meta", "payload": {"id": "child", "parent_thread_id": "missing"}})
                            + '\n{"type":"event_msg","payload":{"type":"task_started"}}\n{"truncated":')
            with path.open("ab") as stream:
                stream.write(b'"\xe4\xb8')  # Host interruption in the middle of a UTF-8 character.
            original = path.read_bytes()
            record, = index_sessions(tmp)
            self.assertTrue(record["parent_missing"])
            self.assertTrue(record["incomplete"])
            self.assertEqual(record["malformed_lines"], [3])
            self.assertEqual(path.read_bytes(), original)

    def test_a_turn_the_endpoint_refused_is_a_failed_truncated_tail(self):
        # 2026-10-15: the gateway refused a request mid-session and the run ended with
        # the session still open. That is a failed tail, not a completion, so the
        # record has to say so without anyone reading the console log.
        events = [
            {"type": "session_meta", "payload": {"id": "child", "parent_thread_id": "parent"}},
            {"type": "event_msg", "payload": {"type": "task_started"}},
            {"type": "response_item", "payload": {"type": "function_call", "call_id": "one"}},
            {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "one"}},
            {"type": "event_msg", "payload": {"type": "turn.failed"}}]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "child.jsonl").write_text("\n".join(json.dumps(e) for e in events))
            (root / "parent.jsonl").write_text(json.dumps({"type": "session_meta",
                                                           "payload": {"id": "parent"}}))
            record, = [r for r in index_sessions(root) if r["id"] == "child"]
            self.assertEqual(record["turns_failed"], 1)
            self.assertEqual(record["turn_state"], "failed")
            self.assertTrue(record["truncated"])
            self.assertTrue(record["incomplete"])
