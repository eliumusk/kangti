"""The launcher owns run naming and the completeness verdict, nothing else."""
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import run


def session(path, thread, parent=None, turns=1, finish=True):
    events = [{"type": "session_meta", "payload": {"id": thread, "parent_thread_id": parent, "agent_path": "/root"}}]
    for turn in range(turns):
        events.append({"type": "event_msg", "payload": {"type": "task_started"}})
        events.append({"type": "response_item", "payload": {"type": "function_call", "call_id": f"{thread}-{turn}"}})
        events.append({"type": "response_item", "payload": {"type": "function_call_output", "call_id": f"{thread}-{turn}"}})
        if finish:
            events.append({"type": "event_msg", "payload": {"type": "task_complete"}})
    path.write_text("\n".join(json.dumps(event) for event in events) + "\n")
    return path


class NamingTests(unittest.TestCase):
    def test_slug_is_short_and_stable(self):
        self.assertEqual(run.run_slug("il20", {"id": "il20-il20rb-site"}), "il20-il20rb")
        self.assertEqual(run.run_slug("pdl1", {"id": "pdl1-vhh-exploration"}), "pdl1-vhh")
        self.assertEqual(run.run_slug("pdl1", None), "pdl1")

    def test_next_name_skips_existing_runs(self):
        day = time.strftime("%Y%m%d", time.gmtime())
        taken = Path("/tmp") / f"{day}-pdl1-explore-001"
        with patch.object(run, "run_directories", return_value=[taken]):
            name = run.next_name("pdl1", {"id": "pdl1"}, "explore")
        self.assertEqual(name, f"{day}-pdl1-explore-002")


class CaptureTests(unittest.TestCase):
    def test_complete_sessions_keep_a_completed_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "sessions").mkdir()
            session(folder / "sessions/parent.jsonl", "parent", turns=2)
            record = run.capture(folder, {"status": "completed"})
            self.assertTrue(record["capture_complete"])
            self.assertEqual(record["status"], "completed")

    def test_unfinished_child_downgrades_a_completed_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "sessions").mkdir()
            session(folder / "sessions/parent.jsonl", "parent")
            session(folder / "sessions/child.jsonl", "child", parent="parent", finish=False)
            record = run.capture(folder, {"status": "completed"})
            self.assertFalse(record["capture_complete"])
            self.assertEqual(record["status"], "incomplete")

    def test_no_sessions_at_all_is_not_a_capture(self):
        with tempfile.TemporaryDirectory() as tmp:
            record = run.capture(tmp, {"status": "completed"})
            self.assertEqual(record["sessions"], [])
            self.assertFalse(record["capture_complete"])
            self.assertEqual(record["status"], "incomplete")


if __name__ == "__main__":
    unittest.main()
