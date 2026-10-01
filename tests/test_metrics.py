import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

from kangti.records.inputs import file_hash
from kangti.io import read_json
from kangti.scoring.metrics.af3 import confidence_metrics, inspect_structure
from research.reference import load_prediction, verified_file
from kangti.scoring.metrics.ipsae import read_table, select_pair
from research.reference import run as replay
from research.reference import verify_reference

ROOT = Path(__file__).resolve().parents[1]
HAS_METRICS = all(importlib.util.find_spec(x) for x in ("numpy", "Bio"))


def reference_request():
    cfg = read_json(ROOT / "research/configs/verification/ipsae-reference.json")
    return {key: read_json(verified_file(ROOT, cfg[key]))
            for key in ("calculator", "reward", "target", "candidates")}


class NativeConfidenceTests(unittest.TestCase):
    def setUp(self):
        self.full = {"atom_chain_ids": ["A", "A", "B"], "atom_plddts": [90, 70, 20],
                     "token_chain_ids": ["A", "B"], "token_res_ids": [1, 1], "pae": [[2, 4], [6, 8]]}

    def test_global_atom_and_full_matrix_means_and_native_summary(self):
        values, missing = confidence_metrics(self.full, {"iptm": 0.8, "ptm": 0.9})
        self.assertEqual(values, {"external_plddt": 0.6, "external_pae": 5.0,
                                  "external_iptm": 0.8, "external_ptm": 0.9})
        self.assertFalse(missing)

    def test_missing_summary_never_becomes_zero_iptm(self):
        values, missing = confidence_metrics(self.full)
        self.assertNotIn("external_iptm", values)
        self.assertNotIn("external_ptm", values)
        self.assertEqual(set(missing), {"external_iptm", "external_ptm"})

    def test_bad_dimensions_scales_and_types_rejected(self):
        changes = [{"atom_plddts": [90]}, {"pae": [[2, 3]]}, {"pae": [[2, 3], [4]]},
                   {"pae": [[2, -1], [3, 4]]}, {"atom_plddts": [90, float("nan"), 20]},
                   {"atom_plddts": [90, True, 20]}, {"atom_plddts": [90, 101, 20]},
                   {"token_res_ids": [1, True]}]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ValueError):
                confidence_metrics(self.full | change)
        for value in (True, -0.1, 1.1, float("inf")):
            with self.subTest(iptm=value), self.assertRaises(ValueError):
                confidence_metrics(self.full, {"iptm": value})

    def test_explicit_pair_and_unique_summary_not_last_row(self):
        wanted = {"Chn1": "A", "Chn2": "B", "Type": "max", "ipSAE": "0.5"}
        unrelated = {"Chn1": "A", "Chn2": "C", "Type": "max", "ipSAE": "0.9"}
        self.assertEqual(select_pair([wanted, unrelated], "B", "A"), wanted)
        for rows in ([unrelated], [wanted, wanted]):
            with self.assertRaises(ValueError): select_pair(rows, "A", "B")

    def test_registered_hash_and_path_cannot_be_bypassed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); raw = root / "input.json"; raw.write_text("original")
            entry = {"path": "input.json", "sha256": file_hash(raw)}
            self.assertEqual(verified_file(root, entry), raw.resolve())
            raw.write_text("tampered")
            with self.assertRaises(ValueError): verified_file(root, entry)
            with self.assertRaises(ValueError): verified_file(root, entry | {"path": "../input.json"})


@unittest.skipUnless(HAS_METRICS, "requires optional metrics dependencies: numpy and biopython")
class PublicMetricReproductionTests(unittest.TestCase):
    def test_public_reference_scores_and_incomplete_reward(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp) / "reference"
            summary = verify_reference(ROOT, "research/configs/verification/ipsae-reference.json", run_dir)
            self.assertEqual(summary["status"], "verified_partial_metrics")
            self.assertEqual(summary["computed_metrics"]["ipsae"], 0.866498)
            self.assertEqual(summary["computed_metrics"]["pdockq2"], 0.7120)
            self.assertAlmostEqual(summary["computed_metrics"]["external_plddt"], 0.8987513257575758)
            self.assertAlmostEqual(summary["computed_metrics"]["external_pae"], 5.273879205688519)
            self.assertEqual(len(summary["missing_metrics"]), 11)
            self.assertIsNone(summary["pass_rate"])
            self.assertFalse(summary["training_admission_allowed"])
            report = read_json(run_dir / "reward-report.json")
            self.assertEqual(report["candidates"][0]["status"], "incomplete")
            self.assertEqual(report["candidates"][0]["checks"]["external_iptm"]["detail"],
                             "native_af3_summary_confidences_missing")
            self.assertNotEqual(summary["out_of_scope_columns"]["LIS"]["published"],
                                summary["out_of_scope_columns"]["LIS"]["recalculated"])
            with self.assertRaises(FileExistsError):
                verify_reference(ROOT, "research/configs/verification/ipsae-reference.json", run_dir)

    def test_target_sequence_candidate_and_modifications_bound_to_raw_files(self):
        request = reference_request()
        entry, paths, full, info = load_prediction(ROOT, request["calculator"], request["candidates"][0], request["target"])
        self.assertEqual(info["modifications"], [{"chain": "A", "position": 160, "ccd": "TPO"},
                                                  {"chain": "A", "position": 161, "ccd": "TPO"}])
        self.assertEqual(info["nonprotein_chains"], ["C", "D", "E"])
        for field in ("target_sequence", "candidate_sequence", "modifications", "prediction_id"):
            bad = copy.deepcopy(request)
            if field == "target_sequence": bad["target"]["chain_sequences"]["A"] = "ACDE"
            elif field == "candidate_sequence": bad["candidates"][0]["sequence"] = "ACDE"
            elif field == "modifications": bad["target"]["modifications"] = []
            else: bad["candidates"][0]["prediction_id"] = "agent-supplied-file"
            with self.subTest(field=field), self.assertRaises(ValueError):
                load_prediction(ROOT, bad["calculator"], bad["candidates"][0], bad["target"])
        with self.assertRaises(ValueError): inspect_structure(paths["structure"], full)
        full["token_res_ids"][0] = 2
        with self.assertRaises(ValueError): inspect_structure(paths["structure"], full, {"TPO": "T"})

    def test_replay_cannot_claim_production_protocol_or_training(self):
        request = reference_request()
        for field, value in (("sample_selection", "best"), ("relax_mode", "single"),
                             ("predictor", "Protenix"), ("ipsae_pae_cutoff", 15)):
            bad = copy.deepcopy(request); bad["reward"]["measurement_protocol"][field] = value
            with tempfile.TemporaryDirectory() as tmp, self.subTest(field=field), self.assertRaises(ValueError):
                replay(ROOT, bad, Path(tmp) / "metrics.json")
        request["reward"]["training_admission_allowed"] = True
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            replay(ROOT, request, Path(tmp) / "metrics.json")


if __name__ == "__main__":
    unittest.main()
