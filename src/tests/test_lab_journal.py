"""The journal is the lab's source of truth; corruption must be loud."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
import unittest

from lab.journal import Journal, JournalError


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.path = Path(self.temporary.name) / "journal.jsonl"
        self.journal = Journal(self.path)

    def tearDown(self):
        self.temporary.cleanup()

    def test_append_and_replay(self):
        event = self.journal.append("experiment_started", {"value": 1}, at="2026-01-01T00:00:00Z")
        self.assertEqual(self.journal.read(), [event])
        self.assertEqual(event["schema_version"], 1)
        self.assertTrue(event["event_id"].startswith("evt-"))
        self.assertEqual(json.loads(self.path.read_text()), event)

    def test_empty_journal_reads_as_empty(self):
        self.assertEqual(self.journal.read(), [])

    def test_malformed_json_is_rejected(self):
        self.path.write_text("{not json}\n")
        with self.assertRaises(JournalError):
            self.journal.read()

    def test_invalid_envelope_is_rejected(self):
        self.path.write_text(json.dumps({
            "schema_version": 1, "event_id": "evt-1", "type": "x",
            "at": "2026-01-01T00:00:00Z",
        }) + "\n")
        with self.assertRaises(JournalError):
            self.journal.read()

    def test_unknown_schema_version_is_rejected(self):
        self.path.write_text(json.dumps({
            "schema_version": 2, "event_id": "evt-1", "type": "x",
            "at": "2026-01-01T00:00:00Z", "data": {},
        }) + "\n")
        with self.assertRaises(JournalError):
            self.journal.read()

    def test_duplicate_event_ids_are_rejected(self):
        event = self.journal.append("note", {"value": 1}, at="2026-01-01T00:00:00Z")
        with self.path.open("a") as handle:
            handle.write(json.dumps(event) + "\n")
        with self.assertRaises(JournalError):
            self.journal.read()

    def test_non_finite_payload_is_rejected_before_writing(self):
        with self.assertRaises(ValueError):
            self.journal.append("note", {"value": float("nan")})
        self.assertEqual(self.journal.read(), [])

    def test_invalid_event_type_is_rejected(self):
        with self.assertRaises(ValueError):
            self.journal.append("", {})

    def test_concurrent_appends_do_not_interleave(self):
        def append(number):
            Journal(self.path).append("probe", {"number": number})

        with ThreadPoolExecutor(max_workers=8) as executor:
            list(executor.map(append, range(50)))
        events = self.journal.read()
        self.assertEqual(len(events), 50)
        self.assertEqual({event["data"]["number"] for event in events}, set(range(50)))


if __name__ == "__main__":
    unittest.main()
