"""Rigid-body perturbation: every variant rotates from the untouched parent."""
from pathlib import Path
import tempfile
import unittest

from Bio.PDB import PDBParser

from biology.perturb import perturb, _samples
from biology.structures import pdb_sequences
from kernel.config import ROOT

SEED = ROOT / "targets/cfl1/seed-complex.pdb"


def _ca_coordinates(path, chain_id):
    structure = PDBParser(QUIET=True).get_structure("x", str(path))
    return [[atom.get_coord().tolist() for atom in chain.get_atoms()
             if atom.get_name() == "CA"]
            for chain in structure[0] if chain.id == chain_id][0]


class PerturbTests(unittest.TestCase):
    def test_twist_variants_rotate_from_the_untouched_parent(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            result = perturb(SEED, directory, count=4, mode="twist", angle_max=30.0)
            self.assertEqual(len(result["variants"]), 4)
            angles = [variant["angle_deg"] for variant in result["variants"]]
            self.assertEqual(angles, sorted(angles))
            for variant in result["variants"]:
                self.assertGreater(variant["binder_ca_rmsd"], 0.0)
                self.assertIsNone(variant["azimuth_deg"])
                # sequences are untouched and the output stays a valid A/B complex
                self.assertEqual(pdb_sequences(Path(variant["structure_file"])),
                                 pdb_sequences(SEED))
                # chain A is not moved
                self.assertEqual(_ca_coordinates(Path(variant["structure_file"]), "A"),
                                 _ca_coordinates(SEED, "A"))
                # larger angle, larger displacement
            rmsds = {variant["angle_deg"]: variant["binder_ca_rmsd"]
                     for variant in result["variants"]}
            self.assertGreater(rmsds[max(rmsds, key=abs)],
                               rmsds[min(rmsds, key=abs)])

    def test_tilt_spans_azimuths_and_odd_counts_never_return_the_parent(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            result = perturb(SEED, directory, count=5, mode="tilt", angle_max=25.0)
            azimuths = [variant["azimuth_deg"] for variant in result["variants"]]
            self.assertEqual(sorted(azimuths), [0.0, 72.0, 144.0, 216.0, 288.0])
            for variant in result["variants"]:
                self.assertNotEqual(variant["angle_deg"], 0.0)
                self.assertGreater(variant["binder_ca_rmsd"], 0.0)
            # tilt variants at the same magnitude point different directions
            files = [Path(variant["structure_file"]) for variant in result["variants"]]
            coordinates = [_ca_coordinates(path, "B")[0] for path in files]
            self.assertTrue(any(coordinates[0] != other for other in coordinates[1:]))

    def test_invalid_parameters_are_explicit(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            with self.assertRaisesRegex(ValueError, "mode must be"):
                perturb(SEED, directory, count=4, mode="spin", angle_max=30.0)
            with self.assertRaisesRegex(ValueError, "count"):
                perturb(SEED, directory, count=0, mode="twist", angle_max=30.0)
            with self.assertRaisesRegex(ValueError, "angle_max"):
                perturb(SEED, directory, count=4, mode="twist", angle_max=0.0)

    def test_samples_nudge_zero_instead_of_returning_the_parent(self):
        angles = [angle for angle, _ in _samples("twist", 5, 30.0)]
        self.assertEqual(len(angles), 5)
        self.assertNotIn(0.0, angles)
        self.assertEqual([angle for angle, _ in _samples("twist", 4, 30.0)],
                         [-18.0, -6.0, 6.0, 18.0])


if __name__ == "__main__":
    unittest.main()
