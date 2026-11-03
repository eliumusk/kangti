"""Audit and peers projections: read-only, threshold-free, provenance-aware."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from lab import Lab
from lab.audit import audit, peers, portfolio
from lab.audit import _flat_tool_name, _participation_ratio


def _spec():
    spec = json.loads((Path(__file__).resolve().parents[2] /
                       "targets/cfl1/target.json").read_text(encoding="utf-8"))
    return next(item for item in spec["targets"]
                if item["id"] == "cfl1-vhh-exploration")


SPEC = _spec()
BINDER = SPEC["seed_binder_sequence"]
CDR3 = SPEC["cdr3_positions"]


def _mutate(sequence, position, residue):
    return sequence[:position - 1] + residue + sequence[position:]


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")

    def tearDown(self):
        self.temporary.cleanup()

    def _register(self, experiment_id, sequence, *, name="pose.pdb", parent_ids=None):
        path = self.root / name
        if not path.exists():
            path.write_text("ATOM      1  CA  ALA A   1\n")
        return self.lab.register_candidates(experiment_id, [{
            "sequence": sequence,
            "structure_file": name,
            "parent_ids": parent_ids or [],
        }])[0]

    def _evaluate(self, experiment_id, candidate, verdict, *, failed_rules=()):
        evaluation = self.lab.request_evaluations(experiment_id, [candidate.id])[0]
        return self.lab.complete_evaluation(
            evaluation.id, status="completed", verdict=verdict,
            failed_rules=tuple(failed_rules),
            checks={} if verdict == "pass" else {"external_iptm": {"status": "fail"}})

    def test_polish_lineage_and_effective_counts(self):
        experiment = self.lab.start_experiment("audit projection")
        base = self._register(experiment.id, _mutate(BINDER, 10, "A"), name="base.pdb")
        child = self._register(experiment.id, _mutate(BINDER, 11, "G"),
                               name="child.pdb", parent_ids=[base.id])
        # grand: one CDR3 variant; twins: another CDR3 variant, distinct framework
        grand = self._register(experiment.id, _mutate(BINDER, CDR3[2], "W"),
                               name="grand.pdb", parent_ids=[child.id])
        twin_a = self._register(experiment.id, _mutate(BINDER, CDR3[0], "H"),
                                name="twin-a.pdb", parent_ids=[child.id])
        twin_b = self._register(experiment.id, _mutate(_mutate(BINDER, CDR3[0], "H"), 40, "Y"),
                                name="twin-b.pdb", parent_ids=[child.id])
        self._evaluate(experiment.id, base, "fail", failed_rules=("external_iptm",))
        self._evaluate(experiment.id, child, "fail", failed_rules=("external_iptm",))
        self._evaluate(experiment.id, grand, "pass")
        self._evaluate(experiment.id, twin_a, "pass")
        self._evaluate(experiment.id, twin_b, "pass")

        row = audit(self.root, history=set(), current_roots=[self.root])
        self.assertEqual(row["candidates"], 5)
        self.assertEqual(row["evaluated"], 5)
        self.assertEqual(row["pass"], 3)
        # lineage: grand has depth 2 (child, base), twins depth 1 (child)
        self.assertEqual(row["polish"]["passes"], 3)
        self.assertEqual(row["polish"]["lineage_depth_max"], 2)
        self.assertEqual(row["polish"]["first_shot"], 0)
        # effective CDR3 count: twins share one CDR3, grand has another -> < 3
        effective = row["effective_independent"]["pass_cdr3"]["effective"]
        self.assertLess(effective, 3.0)
        self.assertGreater(effective, 1.0)

    def test_freshness_uses_injected_history(self):
        experiment = self.lab.start_experiment("freshness")
        reused = self._register(experiment.id, BINDER, name="reused.pdb")
        novel = self._register(experiment.id, _mutate(BINDER, CDR3[-1], "M"),
                               name="novel.pdb")
        self._evaluate(experiment.id, reused, "pass")
        self._evaluate(experiment.id, novel, "pass")
        row = audit(self.root, history={BINDER}, current_roots=[self.root])
        self.assertEqual(row["pass"], 2)
        self.assertEqual(row["fresh_pass"], 1)
        history_cdr3 = BINDER[CDR3[0] - 1:CDR3[-1]]
        novel_is_fresh_cdr3 = novel.sequence[CDR3[0] - 1:CDR3[-1]] != history_cdr3
        self.assertEqual(row["fresh_cdr3"], 1 if novel_is_fresh_cdr3 else 0)

    def test_history_discovery_uses_campaign_kind_not_directory_name(self):
        from lab.audit import _historical_dirs
        history = Path(self.temporary.name) / "history"
        experiment_root = history / "unrelated-name"
        test_root = history / "cfl1-smoke"
        experiment = Lab.initialize(experiment_root, "cfl1", "cfl1-vhh-exploration")
        experiment.start_experiment("real experiment")
        Lab.initialize(test_root, "cfl1", "cfl1-vhh-exploration", kind="test")
        roots = _historical_dirs("cfl1", [history], [])
        self.assertEqual(roots, [experiment_root])

    def test_cold_start_defaults_to_empty_history(self):
        cold_root = Path(self.temporary.name) / "cold-campaign"
        Lab.initialize(cold_root, "cfl1", "cfl1-vhh-exploration",
                       context={"cold_start": True})
        with mock.patch("lab.audit._scan_history", return_value=set()) as scan:
            row = audit(cold_root)
        self.assertEqual(row["candidates"], 0)
        self.assertEqual(scan.call_args.args[2], [])

    def test_cross_length_candidate_has_no_seed_relative_cdr3(self):
        experiment = self.lab.start_experiment("different scaffold")
        # The stored CDR3 window indexes the reference binder; a design of
        # another length has no defensible slice without renumbering.
        longer = "QVQL" + BINDER + "GGGGS"
        candidate = self._register(experiment.id, longer, name="long.pdb")
        self._evaluate(experiment.id, candidate, "pass")
        row = audit(self.root, history=set(), current_roots=[self.root])
        self.assertEqual(row["fresh_pass"], 1)
        self.assertEqual(row["fresh_cdr3"], 0)
        self.assertEqual(row["fresh_cdr3_unevaluable"], 1)
        self.assertEqual(row["cdr3_evaluable"]["fresh"], 0)
        self.assertEqual(row["effective_independent"]["pass_cdr3"]["effective"], 0.0)

    def test_tool_names_are_flat_for_old_and_new_runs(self):
        experiment = self.lab.start_experiment("tool names")
        legacy = self.lab.start_tool_run("builtin-science", "design",
                                         {"sequence": "ACDE"}, experiment_id=experiment.id)
        self.lab.complete_tool_run(legacy.id, status="completed", outputs={})
        modern = self.lab.start_tool_run("sample", "sample",
                                         {"positions": "all"}, experiment_id=experiment.id)
        self.lab.complete_tool_run(modern.id, status="failed", error="boom")
        row = audit(self.root, history=set(), current_roots=[self.root])
        self.assertEqual(row["tool_runs_by_name"], {"design": 1, "sample": 1})
        self.assertEqual(_flat_tool_name("builtin-science", "reward"), "reward")
        self.assertEqual(_flat_tool_name("boltzgen", "generate"), "boltzgen")

    def test_pass_attribution_names_experiment_and_origin(self):
        experiment = self.lab.start_experiment("attribution")
        candidate = self._register(experiment.id, _mutate(BINDER, CDR3[0], "H"),
                                   name="attr.pdb")
        self._evaluate(experiment.id, candidate, "pass")
        row = audit(self.root, history=set(), current_roots=[self.root])
        self.assertEqual(row["pass_attribution"], [{
            "candidate": candidate.id,
            "experiment": experiment.id,
            "origin_tool": None,
            "parent_count": 0,
        }])

    def test_participation_ratio_extremes(self):
        identical = _participation_ratio(["ACDE", "ACDE", "ACDE"])
        self.assertAlmostEqual(identical["effective"], 1.0)
        far = _participation_ratio(["AAAA", "CCCC", "GGGG"])
        self.assertAlmostEqual(far["effective"], 3.0)
        empty = _participation_ratio([])
        self.assertEqual(empty["effective"], 0.0)


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root_a = Path(self.temporary.name) / "flock-a"
        self.root_b = Path(self.temporary.name) / "flock-b"

    def tearDown(self):
        self.temporary.cleanup()

    def _campaign(self, root, sequences):
        lab = Lab.initialize(root, "cfl1", "cfl1-vhh-exploration")
        (root / "pose.pdb").write_text("ATOM      1  CA  ALA A   1\n")
        experiment = lab.start_experiment("flock portfolio")
        candidates = lab.register_candidates(experiment.id, [
            {"sequence": sequence, "structure_file": "pose.pdb"}
            for sequence in sequences])
        for candidate in candidates:
            evaluation = lab.request_evaluations(experiment.id, [candidate.id])[0]
            lab.complete_evaluation(evaluation.id, status="completed", verdict="pass")

    def test_portfolio_counts_shared_and_unique_value(self):
        shared, unique_a, unique_b = "ACDE", "ACDF", "ACDG"
        self._campaign(self.root_a, [shared, unique_a])
        self._campaign(self.root_b, [shared, unique_b])
        row = portfolio([self.root_a, self.root_b], history=set())
        self.assertEqual(row["agents"], 2)
        self.assertEqual(row["totals"]["pass_records"], 4)
        self.assertEqual(row["totals"]["unique_pass_sequences"], 3)
        self.assertEqual(row["cross_agent"]["shared_sequences"], 1)
        self.assertEqual(row["cross_agent"]["unique_to_one_agent"], 2)
        self.assertEqual(row["coverage"]["passing_agents"], 2)
        self.assertEqual([item["pass"] for item in row["per_agent"]], [2, 2])
        self.assertGreater(row["totals"]["effective_independent"]["effective"], 1.0)


class PeersTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temporary.cleanup()

    def _campaign(self, name):
        root = Path(self.temporary.name) / name
        lab = Lab.initialize(root, "cfl1", "cfl1-vhh-exploration")
        return root, lab

    def test_claims_and_conclusions_across_campaigns(self):
        root_a, lab_a = self._campaign("agent-a")
        root_b, lab_b = self._campaign("agent-b")
        running = lab_a.start_experiment("agent A claims the second pose basin")
        closed = lab_b.start_experiment("agent B falsified the motif route")
        lab_b.close_experiment(closed.id, "0/32 pass; Stage-I dominates", abandoned=True)

        rows = peers([root_a, root_b])
        self.assertEqual([row["campaign"] for row in rows], ["agent-a", "agent-b"])
        by_campaign = {row["campaign"]: row for row in rows}
        claim = by_campaign["agent-a"]["experiments"][0]
        self.assertEqual(claim["hypothesis"], "agent A claims the second pose basin")
        self.assertEqual(claim["status"], "running")
        self.assertIsNone(claim["conclusion"])
        verdict = by_campaign["agent-b"]["experiments"][0]
        self.assertEqual(verdict["status"], "abandoned")
        self.assertIn("Stage-I", verdict["conclusion"])
        self.assertEqual(running.id, claim["id"])


if __name__ == "__main__":
    unittest.main()
