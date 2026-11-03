"""Prior cards: read-only experience sedimentation over journals."""
import json
import tempfile
import unittest
from pathlib import Path

from lab import Lab
from lab.priors import _dominant_route, prior_card, render_card


class PriorCardTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.history = Path(self.temporary.name) / "runs"
        self.history.mkdir()
        self.root = self.history / "20261024-cfl1-vhh-lab-001"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")
        (self.root / "seed.pdb").write_text("ATOM      1  CA  ALA A   1\n")
        self.experiment = self.lab.start_experiment("test prior card route")
        candidates = self.lab.register_candidates(self.experiment.id, [
            {"sequence": "ACDE", "structure_file": "seed.pdb"},
            {"sequence": "ACDF", "structure_file": "seed.pdb"},
        ])
        evaluation = self.lab.request_evaluations(
            self.experiment.id, [candidates[0].id])[0]
        self.lab.complete_evaluation(evaluation.id, status="completed",
                                     verdict="fail", failed_rules=("ipsae",))
        evaluation2 = self.lab.request_evaluations(
            self.experiment.id, [candidates[1].id])[0]
        self.lab.complete_evaluation(evaluation2.id, status="completed",
                                     verdict="pass")
        # A completed sample tool run is the journal fact that classifies the
        # experiment as sequence-resampling; record it through the facade
        # (production campaigns record completed runs the same way).
        run = self.lab.start_tool_run("sample", "sample",
                                       {"positions": "1-4"},
                                       experiment_id=self.experiment.id)
        self.lab.complete_tool_run(run.id, status="completed",
                                   outputs={"sequence_count": 1})
        self.lab.close_experiment(self.experiment.id, "route partially works")

    def tearDown(self):
        self.temporary.cleanup()

    def test_prior_card_projects_journals(self):
        card = prior_card("cfl1", history_roots=[self.history])
        self.assertEqual(card["campaigns"], 1)
        self.assertEqual(card["evaluated"], 2)
        self.assertEqual(card["passes"], 1)
        self.assertEqual(card["failure_axes"], {"ipsae": 1})
        self.assertTrue(any(r["route"] == "sequence-resampling" and r["productive"]
                            for r in card["routes"]))
        self.assertEqual(card["experiments"][0]["conclusion"], "route partially works")

    def test_discovery_uses_campaign_identity_and_kind(self):
        legacy_root = self.history / "directory-name-does-not-identify-the-target"
        legacy_lab = Lab.initialize(legacy_root, "cfl1", "cfl1-vhh-exploration")
        legacy_lab.start_experiment("legacy campaign without kind")
        legacy_config = legacy_root / "lab.json"
        legacy = json.loads(legacy_config.read_text())
        legacy["campaign"].pop("kind")
        legacy_config.write_text(json.dumps(legacy))
        test_root = self.history / "cfl1-smoke"
        Lab.initialize(test_root, "cfl1", "cfl1-vhh-exploration", kind="test")
        empty_root = self.history / "cfl1-empty"
        Lab.initialize(empty_root, "cfl1", "cfl1-vhh-exploration")

        card = prior_card("cfl1", history_roots=[self.history])
        self.assertEqual(card["campaigns"], 2)
        self.assertEqual(set(card["sources"]), {str(self.root), str(legacy_root)})
        self.assertNotIn(str(test_root), card["sources"])

        scoped = prior_card("cfl1", history_roots=[self.history], current_roots=[legacy_root])
        self.assertEqual(scoped["sources"], [str(self.root)])

    def test_render_contains_essentials(self):
        card = prior_card("cfl1", history_roots=[self.history])
        text = render_card(card)
        self.assertIn("cfl1 靶点先验卡", text)
        self.assertIn("ipsae×1", text)
        self.assertIn("sequence-resampling", text)
        self.assertIn("1/2 pass", text)

    def test_route_falsification_is_projected(self):
        experiment = self.lab.start_experiment("second direction, falsified")
        candidate = self.lab.register_candidates(experiment.id, [
            {"sequence": "ACDG", "structure_file": "seed.pdb"}])[0]
        evaluation = self.lab.request_evaluations(experiment.id, [candidate.id])[0]
        self.lab.complete_evaluation(evaluation.id, status="completed",
                                     verdict="fail", failed_rules=("ipsae",))
        run = self.lab.start_tool_run("sample", "sample", {"positions": "1-4"},
                                       experiment_id=experiment.id)
        self.lab.complete_tool_run(run.id, status="completed",
                                   outputs={"sequence_count": 1})
        self.lab.close_experiment(experiment.id, "route falsified: zero pass")
        card = prior_card("cfl1", history_roots=[self.history])
        route = next(item for item in card["routes"]
                     if item["route"] == "sequence-resampling")
        self.assertEqual(route["confirmed"], 1)
        self.assertEqual(route["falsified"], 1)
        self.assertIn("1 证伪", render_card(card))

    def test_unknown_target_is_empty_not_error(self):
        card = prior_card("no-such-target", history_roots=[self.history])
        self.assertEqual(card["campaigns"], 0)
        self.assertEqual(card["passes"], 0)

    def test_dominant_route_classification(self):
        from collections import Counter
        self.assertEqual(_dominant_route(Counter({"sample": 3, "design": 1})),
                         "sequence-resampling")
        self.assertEqual(_dominant_route(Counter({"boltzgen": 1})),
                         "generator: boltzgen")
        self.assertEqual(_dominant_route(Counter({"perturb": 2})),
                         "pose-enumeration")
        self.assertEqual(_dominant_route(Counter()), "baseline/control")


if __name__ == "__main__":
    unittest.main()
