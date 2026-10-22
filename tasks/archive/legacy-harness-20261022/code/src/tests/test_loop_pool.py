"""The candidate pool: event stream append, disk rebuild, dedup, near-miss ranking."""
import json
from pathlib import Path
import tempfile
import unittest

from loop.pool import (Pool, candidate_id, cdr3_of, failure_margin, load_history, rules_passed)


def proposal(pool, cid, sequence, **overrides):
    event = {"type": "proposed", "round": 1, "id": cid, "sequence": sequence,
             "structure_file": f"workers/loop/design/{cid}/design.pdb",
             "parent_id": None, "operator": "resample_pose_cdr", "generation": 1,
             "params": {}, "cdr3": None, "cdr_positions": [2], "cdr3_positions": [3]}
    event.update(overrides)
    pool.append(event)


class PoolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pool = Pool(Path(self.tmp.name) / "workers" / "loop")

    def tearDown(self):
        self.tmp.cleanup()

    def test_append_and_rebuild_from_disk_give_the_same_state(self):
        proposal(self.pool, "cand-a", "ACDEFGHIKLMNPQRSTVWY")
        proposal(self.pool, "cand-b", "YYYYYYYYYY", operator="directed_point")
        self.pool.append({"type": "scored", "id": "cand-a", "status": "fail", "failed_rules": ["ipsae"],
                          "not_evaluated_rules": [], "unavailable_rules": [], "rules_passed": 14,
                          "short_circuited": None,
                          "checks": {"ipsae": {"value": 0.4, "status": "fail", "op": "ge", "threshold": 0.6}},
                          "scored_at": "t"})
        fresh = Pool(self.pool.directory).rebuild()
        self.assertEqual(sorted(fresh.candidates), ["cand-a", "cand-b"])
        self.assertEqual(fresh.candidates["cand-a"]["scored"]["status"], "fail")
        self.assertEqual(fresh.unscored()[0]["id"], "cand-b")
        self.assertEqual(fresh.sequences["ACDEFGHIKLMNPQRSTVWY"], "cand-a")

    def test_duplicate_sequence_or_id_is_rejected(self):
        proposal(self.pool, "cand-a", "SAMESEQUENCE")
        with self.assertRaises(ValueError):
            proposal(self.pool, "cand-b", "SAMESEQUENCE")
        with self.assertRaises(ValueError):
            proposal(self.pool, "cand-a", "OTHERSEQUENCE")

    def test_rebuild_skips_identical_duplicate_lines(self):
        proposal(self.pool, "cand-a", "SOMESEQUENCE")
        with self.pool.path.open("a") as handle:
            handle.write(json.dumps({"type": "proposed", "round": 2, "id": "cand-a",
                                     "sequence": "SOMESEQUENCE",
                                     "structure_file": "x/design.pdb"}) + "\n")
        fresh = Pool(self.pool.directory).rebuild()
        self.assertEqual(sorted(fresh.candidates), ["cand-a"])
        self.assertEqual(fresh.duplicates_skipped, 1)

    def test_rebuild_rejects_a_conflicting_duplicate_line(self):
        proposal(self.pool, "cand-a", "SOMESEQUENCE")
        with self.pool.path.open("a") as handle:
            handle.write(json.dumps({"type": "proposed", "round": 2, "id": "cand-a",
                                     "sequence": "DIFFERENTSEQUENCE",
                                     "structure_file": "x/design.pdb"}) + "\n")
        with self.assertRaises(ValueError):
            Pool(self.pool.directory).rebuild()

    def test_near_misses_rank_by_rules_passed_then_margin(self):
        close = {"ipsae": {"value": 0.59, "status": "fail", "op": "ge", "threshold": 0.6}}
        far = {"ipsae": {"value": 0.10, "status": "fail", "op": "ge", "threshold": 0.6}}
        proposal(self.pool, "fourteen-far", "SEQAAAAAAAA", cdr_positions=[2])
        proposal(self.pool, "thirteen-close", "SEQBBBBBBBB")
        proposal(self.pool, "fourteen-close", "SEQCCCCCCCC")
        self.pool.append({"type": "scored", "id": "fourteen-far", "status": "fail",
                          "failed_rules": ["ipsae"], "rules_passed": 14,
                          "checks": far, "scored_at": "t"})
        self.pool.append({"type": "scored", "id": "thirteen-close", "status": "fail",
                          "failed_rules": ["ipsae"], "rules_passed": 13,
                          "checks": close, "scored_at": "t"})
        self.pool.append({"type": "scored", "id": "fourteen-close", "status": "fail",
                          "failed_rules": ["ipsae"], "rules_passed": 14,
                          "checks": close, "scored_at": "t"})
        proposal(self.pool, "passer", "SEQDDDDDDDD")
        self.pool.append({"type": "scored", "id": "passer", "status": "pass", "failed_rules": [],
                          "rules_passed": 15, "checks": {}, "scored_at": "t"})
        self.assertEqual([c["id"] for c in self.pool.near_misses(13, 15)],
                         ["fourteen-close", "fourteen-far", "thirteen-close"])
        self.assertEqual([c["id"] for c in self.pool.near_misses(14, 15)], ["fourteen-close", "fourteen-far"])

    def test_view_marks_novelty_and_counts_rules(self):
        proposal(self.pool, "cand-a", "KNOWNSEQUENCE")
        self.pool.append({"type": "scored", "id": "cand-a", "status": "fail",
                          "failed_rules": ["clashes"], "not_evaluated_rules": ["sc_rmsd"],
                          "unavailable_rules": [], "rules_passed": 13,
                          "checks": {"clashes": {"value": 3, "status": "fail", "op": "lt", "threshold": 1},
                                     "sc_rmsd": {"value": None, "status": "not_evaluated", "op": "lt",
                                                 "threshold": 6.0}},
                          "scored_at": "t"})
        view = self.pool.view(history={"sequences": ["KNOWNSEQUENCE"], "passing": [], "cdr3s": []},
                              seed={"sequence": "SEED"}, site="s1")
        self.assertEqual(view["schema_version"], 1)
        self.assertEqual(view["site"], "s1")
        row = view["candidates"][0]
        self.assertEqual(row["status"], "fail")
        self.assertEqual(row["rules_passed"], 13)
        self.assertEqual(row["novelty"], "reused")
        self.assertEqual(view["totals"], {"proposed": 1, "scored": 1, "passed": 0})

    def test_small_helpers(self):
        checks = {"a": {"status": "pass"}, "b": {"status": "fail"},
                  "c": {"status": "not_evaluated"}, "d": {"status": "unavailable"}}
        self.assertEqual(rules_passed(checks), 1)
        self.assertEqual(cdr3_of("ABCDEFG", [2, 4, 6]), "BDF")
        self.assertIsNone(cdr3_of("AB", [5]))
        margin_far = failure_margin({"x": {"value": 0.1, "threshold": 0.6}}, ["x"])
        margin_close = failure_margin({"x": {"value": 0.59, "threshold": 0.6}}, ["x"])
        self.assertLess(margin_close, margin_far)
        self.assertEqual(candidate_id("directed_point", 2, "SEQ"), candidate_id("directed_point", 2, "SEQ"))


class HistoryTests(unittest.TestCase):
    def build_run(self, root, name, site, started, sequences, statuses, cdr3):
        run = Path(root) / "runs" / name
        panel = run / "workers" / "task" / "reward-01"
        panel.mkdir(parents=True)
        (run / "run.json").write_text(json.dumps({"site": site, "started_at": started, "label": "x"}))
        candidates = [{"id": f"c{index}", "sequence": sequence, "structure_file": "x.pdb"}
                      for index, sequence in enumerate(sequences)]
        (panel / "request.json").write_text(json.dumps({"candidates": candidates}))
        rows = [{"id": f"c{index}", "status": status, "failed_rules": []} for index, status in enumerate(statuses)]
        (panel / "reward-report.json").write_text(json.dumps({"candidates": rows, "measurement_complete": True}))
        numbered = run / "workers" / "task" / "numbered" / "seed"
        numbered.mkdir(parents=True)
        # IMGT positions 104..118; the CDR3 rule (biology.numbering.mapping) reads 105..117.
        letters = "X" + cdr3 + "X"
        numbering = [[[position, " "], letter] for position, letter in
                     zip(range(104, 119), letters)]
        (numbered / "numbering.json").write_text(json.dumps({"raw": {"numbering": numbering}}))
        return run

    def test_load_history_collects_sequences_passing_and_cdr3s(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build_run(tmp, "20261001-a-x-001", "s1", "2026-10-01T00:00:00+00:00",
                           ["OLDSEQ", "PASSSEQ"], ["fail", "pass"], "AAAAAAAAAAAAA")
            self.build_run(tmp, "20261002-a-x-001", "s1", "2026-10-02T00:00:00+00:00",
                           ["NEWERSEQ"], ["fail"], "BBBBBBBBBBBBB")
            (Path(tmp) / "runs" / "other-site").mkdir()
            (Path(tmp) / "runs" / "other-site" / "run.json").write_text(
                json.dumps({"site": "s2", "started_at": "2026-10-01T00:00:00+00:00"}))
            history = load_history(tmp, "s1")
            self.assertEqual(history["runs"], 2)
            self.assertEqual(history["sequences"], ["NEWERSEQ", "OLDSEQ", "PASSSEQ"])
            self.assertEqual(history["passing"], [{"sequence": "PASSSEQ", "run": "20261001-a-x-001"}])
            self.assertEqual(history["cdr3s"], ["AAAAAAAAAAAAA", "BBBBBBBBBBBBB"])

    def test_load_history_collects_structures_for_passing_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.build_run(tmp, "20261001-a-x-001", "s1", "2026-10-01T00:00:00+00:00",
                                 ["OLDSEQ", "PASSSEQ"], ["fail", "pass"], "AAAAAAAAAAAAA")
            structure = run / "workers" / "task" / "c1.pdb"
            structure.write_text("ATOM\n")
            panel = run / "workers" / "task" / "reward-01"
            request = json.loads((panel / "request.json").read_text())
            request["candidates"][1]["structure_file"] = "workers/task/c1.pdb"
            (panel / "request.json").write_text(json.dumps(request))
            history = load_history(tmp, "s1")
            self.assertEqual(history["passing"],
                             [{"sequence": "PASSSEQ", "run": "20261001-a-x-001",
                               "structure": str(structure)}])

    def test_load_history_collects_near_misses_with_structures(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.build_run(tmp, "20261001-a-x-001", "s1", "2026-10-01T00:00:00+00:00",
                                 ["OLDSEQ", "NEARSEQ"], ["fail", "fail"], "AAAAAAAAAAAAA")
            panel = run / "workers" / "task" / "reward-01"
            report = json.loads((panel / "reward-report.json").read_text())
            report["candidates"][1]["checks"] = {f"rule{i}": {"status": "pass"} for i in range(13)}
            report["candidates"][1]["failed_rules"] = ["ipsae"]
            (panel / "reward-report.json").write_text(json.dumps(report))
            structure = run / "workers" / "task" / "c1.pdb"
            structure.write_text("ATOM\n")
            request = json.loads((panel / "request.json").read_text())
            request["candidates"][1]["structure_file"] = "workers/task/c1.pdb"
            (panel / "request.json").write_text(json.dumps(request))
            history = load_history(tmp, "s1")
            self.assertEqual(history["passing"], [])
            self.assertEqual(history["near_misses"],
                             [{"sequence": "NEARSEQ", "run": "20261001-a-x-001",
                               "rules_passed": 13, "structure": str(structure)}])

    def test_load_history_excludes_the_current_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build_run(tmp, "20261001-a-x-001", "s1", "2026-10-01T00:00:00+00:00",
                           ["OLDSEQ"], ["pass"], "AAAAAAAAAAAAA")
            history = load_history(tmp, "s1", exclude="20261001-a-x-001")
            self.assertEqual(history["runs"], 0)
            self.assertEqual(history["sequences"], [])


if __name__ == "__main__":
    unittest.main()
