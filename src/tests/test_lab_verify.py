"""Binding-evidence second opinion: advisory, read-only, family-aggregated."""
import tempfile
import unittest
from pathlib import Path

from lab import Lab
from lab.verify import binding_evidence, verify_candidate

METRICS = {
    "ipsae": 0.70,
    "external_iptm": 0.85,
    "pdockq2": 0.60,
    "external_pae": 4.0,
    "interface_shape_comp": 0.70,
    "interface_hbonds": 6.0,
    "percent_interface_cdr": 0.70,
    "cdr3_hotspot_contacts": 5,
    "binder_near_hotspot": True,
}


class VerifyTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")
        (self.root / "pose.pdb").write_text("ATOM      1  CA  ALA A   1\n")
        self.experiment = self.lab.start_experiment("verify projection")
        self.candidate = self.lab.register_candidates(self.experiment.id, [{
            "sequence": "ACDE", "structure_file": "pose.pdb"}])[0]

    def tearDown(self):
        self.temporary.cleanup()

    def _complete(self, metrics):
        evaluation = self.lab.request_evaluations(
            self.experiment.id, [self.candidate.id])[0]
        checks = {name: {"value": value, "status": "pass"}
                  for name, value in metrics.items()}
        self.lab.complete_evaluation(evaluation.id, status="completed",
                                     verdict="pass", checks=checks)

    def test_family_score_and_band(self):
        self._complete(METRICS)
        result = verify_candidate(self.root, self.candidate.id)
        self.assertEqual(result["band"], "strong")
        self.assertGreater(result["binding_evidence"], 0.7)
        self.assertEqual(set(result["families"]), {"af3", "physical", "epitope"})
        self.assertEqual(result["verdict"], "pass")
        self.assertEqual(result["note"].split(";")[0], "advisory only")

    def test_missing_af3_is_insufficient_not_a_silent_default(self):
        partial = {name: value for name, value in METRICS.items()
                   if name not in ("ipsae", "external_iptm", "pdockq2",
                                   "external_pae")}
        result = binding_evidence(partial)
        self.assertIsNone(result["binding_evidence"])
        self.assertEqual(result["band"], "insufficient")
        self.assertIn("ipsae", result["missing"])

    def test_unknown_candidate_is_an_error(self):
        with self.assertRaises(ValueError):
            verify_candidate(self.root, "cand-does-not-exist")

    def test_candidate_without_evaluation_is_an_error(self):
        with self.assertRaises(ValueError):
            verify_candidate(self.root, self.candidate.id)


if __name__ == "__main__":
    unittest.main()
