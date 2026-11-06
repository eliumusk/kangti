import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from biology.af3 import confidence_metrics
from biology.v5_metrics import normalize, normalize_boltz, normalize_mol
from utils import read_json, write_json


CIF_HEADER = """data_test
loop_
_atom_site.group_PDB
_atom_site.id
_atom_site.type_symbol
_atom_site.label_atom_id
_atom_site.label_comp_id
_atom_site.label_asym_id
_atom_site.label_seq_id
_atom_site.Cartn_x
_atom_site.Cartn_y
_atom_site.Cartn_z
_atom_site.B_iso_or_equiv
_atom_site.pdbx_PDB_model_num
"""


def cif_text():
    lines = [CIF_HEADER]
    number = 1
    for chain, residues, x in (("A", ("ALA", "GLY"), 0.0), ("B", ("SER",), 10.0)):
        for residue_number, residue in enumerate(residues, 1):
            for atom, element, score in (("N", "N", 90), ("CA", "C", 80), ("C", "C", 70), ("O", "O", 60)):
                lines.append(f"ATOM {number} {element} {atom} {residue} {chain} {residue_number} {x:.3f} 0.000 0.000 {score:.2f} 1\n")
                number += 1
    return "".join(lines) + "#\n"


class NativeAdapterTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.cif = self.root / "model.cif"
        self.cif.write_text(cif_text())
        self.summary = self.root / "summary.json"
        write_json(self.summary, {"ptm": 0.8, "iptm": 0.75})
        self.pae = [[1.0, 2.0, 5.0], [2.0, 1.0, 4.0], [5.0, 4.0, 1.0]]

    def tearDown(self):
        self.temporary.cleanup()

    def assert_valid(self, paths, expected_iptm=0.75):
        full = read_json(paths["full_data"])
        self.assertEqual(full["token_chain_ids"], ["A", "A", "B"])
        self.assertEqual(full["token_res_ids"], [1, 2, 1])
        self.assertEqual(full["pae"], self.pae)
        values, missing = confidence_metrics(full, read_json(paths["summary"]))
        self.assertFalse(missing)
        self.assertAlmostEqual(values["external_plddt"], 0.75)
        self.assertAlmostEqual(values["external_iptm"], expected_iptm)

    def test_generic_native_cif_and_pae(self):
        self.assert_valid(normalize(self.cif, self.pae, self.summary, self.root / "generic", "chai1"))

    def test_boltz_atom_plddt_and_pae(self):
        import numpy as np
        np.savez(self.root / "plddt.npz", plddt=np.array([0.75, 0.75, 0.75]))
        np.savez(self.root / "pae.npz", pae=np.array(self.pae))
        boltz_summary = self.root / "boltz-native-summary.json"
        write_json(boltz_summary, read_json(self.summary) | {"iptm": 0.8, "pair_chains_iptm": {
            "0": {"0": 0.8, "1": 0.75}, "1": {"0": 0.75, "1": 0.8}}})
        paths = normalize_boltz(self.cif, self.root / "pae.npz", self.root / "plddt.npz",
                                boltz_summary, self.root / "boltz")
        self.assert_valid(paths, expected_iptm=0.8)
        self.assertEqual(read_json(paths["summary"])["chain_pair_iptm"], [[0.8, 0.75], [0.75, 0.8]])

    def test_mol_native_token_mapping_and_scale(self):
        native = {"token_asym_id": [0, 0, 1], "atom_to_token_idx": [0] * 4 + [1] * 4 + [2] * 4,
                  "atom_plddt": [0.9, 0.8, 0.7, 0.6] * 3, "token_pair_pae": self.pae}
        full = self.root / "full.json"
        write_json(full, native)
        self.assert_valid(normalize_mol(self.cif, full, self.summary, self.root / "mol"))
        rounded = native | {"atom_plddt": [0.895] + native["atom_plddt"][1:]}
        rounded_path = self.root / "rounded.json"
        write_json(rounded_path, rounded)
        self.assert_valid(normalize_mol(self.cif, rounded_path, self.summary, self.root / "rounded"))
        bad = self.root / "bad.json"
        write_json(bad, native | {"token_asym_id": [0, 1, 1]})
        with self.assertRaisesRegex(ValueError, "chain mapping"):
            normalize_mol(self.cif, bad, self.summary, self.root / "bad")
    def test_local_metrics_use_native_atom_scores(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from biology.v5_metrics import local_metrics
        target = {"hotspots": [1], "cdr_positions": [1], "cdr3_positions": [1]}
        full = {"token_chain_ids": ["A", "A", "B"], "token_res_ids": [1, 2, 1], "pae": self.pae}
        source = SimpleNamespace(get_residue_contacts=lambda *args: {(1, 1): {}})
        with patch("biology.geometry.upstream", return_value=source):
            values, _ = local_metrics(self.root / "relaxed.pdb", self.cif, full, target,
                                      {"residue_contact_distance_angstrom": 6.0})
        self.assertEqual(values["interface_pae"], 5.0)
        self.assertEqual(values["hotspot_pae"], 5.0)
        self.assertAlmostEqual(values["interface_plddt"], 0.75)
        self.assertAlmostEqual(values["cdr3_plddt"], 0.75)


if __name__ == "__main__":
    unittest.main()
