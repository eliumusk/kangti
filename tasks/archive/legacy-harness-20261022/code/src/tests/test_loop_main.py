"""Loop main-loop plumbing: structure validation and the quarantine path."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from loop.__main__ import quarantine_invalid, structure_matches
from loop.pool import Pool
from utils import iter_jsonl

TARGET_A = "ANTIGENAAA"
SEQ = "QVQLVESGG"


class StructureMatchTests(unittest.TestCase):
    def test_match_requires_both_chains(self):
        self.assertTrue(structure_matches({"A": TARGET_A, "B": SEQ}, TARGET_A, SEQ))
        self.assertFalse(structure_matches({"A": "SHORT", "B": SEQ}, TARGET_A, SEQ))
        self.assertFalse(structure_matches({"A": TARGET_A, "B": "OTHER"}, TARGET_A, SEQ))
        self.assertFalse(structure_matches({"A": TARGET_A}, TARGET_A, SEQ))


class QuarantineTests(unittest.TestCase):
    def _context(self):
        return {"target": {"chain_sequences": {"A": TARGET_A}},
                "reward": {"rules": [{"name": "r1"}, {"name": "r2"}]}}

    def test_unvalidated_mismatching_candidate_is_quarantined(self):
        with tempfile.TemporaryDirectory() as tmp:
            pool = Pool(Path(tmp) / "loop")
            for cid in ("good", "bad", "skip"):
                pool.append({"type": "proposed", "round": 1, "id": cid, "sequence": SEQ + cid,
                             "structure_file": f"x/{cid}.pdb", "parent_id": None,
                             "operator": "reproduce", "generation": 1,
                             "params": {"structure_validated": True} if cid == "skip" else {}})
            records = list(pool.ordered)

            def fake_inspect(context, work, tool, output_rel, extra, timeout):
                cid = output_rel.rsplit("/", 1)[-1]
                return {"chain_sequences": {"A": TARGET_A,
                                            "B": SEQ + cid if cid != "bad" else "MUTATED"}}

            with patch("loop.__main__.call_tools", side_effect=fake_inspect):
                valid = quarantine_invalid(self._context(), Path(tmp), pool, records)

            self.assertEqual([r["id"] for r in valid], ["good", "skip"])
            self.assertEqual(pool.candidates["bad"]["scored"]["status"], "incomplete")
            self.assertEqual(pool.candidates["bad"]["scored"]["unavailable_rules"], ["r1", "r2"])
            self.assertIsNone(pool.candidates["good"]["scored"])
            notes = [e for _, e in iter_jsonl(pool.path)
                     if e and e.get("type") == "note" and "quarantined" in e.get("note", "")]
            self.assertEqual(len(notes), 1)


if __name__ == "__main__":
    unittest.main()
