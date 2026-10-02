import tempfile
import unittest
from pathlib import Path
from utils import file_hash, verified_file
from biology.af3 import confidence_metrics
from biology.ipsae import select_pair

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
