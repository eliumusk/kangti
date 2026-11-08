"""Real Rosetta regression for silently ignored disulfide mutations."""
from pathlib import Path
import tempfile
import unittest

from biology.repack import build
from biology.structures import pdb_sequences

ROOT = Path(__file__).resolve().parents[2]


class RepackTests(unittest.TestCase):
    def test_requested_disulfide_mutations_are_present_in_output(self):
        import pyrosetta as pr
        source = ROOT / 'targets/il4ra/seed-complex.pdb'
        chains = pdb_sequences(source)
        sequence = chains['B'][:32] + 'S' + chains['B'][33:104] + 'A' + chains['B'][105:]
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'design.pdb'
            build(source, sequence, output, 20260929)
            self.assertEqual(pdb_sequences(output), chains | {'B': sequence})
            before = pr.pose_from_pdb(str(source))
            after = pr.pose_from_pdb(str(output))
            for i in range(1, before.total_residue() + 1):
                for atom in ('N', 'CA', 'C', 'O'):
                    self.assertLess(before.residue(i).xyz(atom).distance(after.residue(i).xyz(atom)), .002)
            affected = {before.pdb_info().pdb2pose('B', i) for i in (33, 105)}
            bonds = pr.rosetta.utility.vector1_std_pair_unsigned_long_unsigned_long_t()
            pr.rosetta.core.conformation.disulfide_bonds(before.conformation(), bonds)
            retained = 0
            for bond in bonds:
                if {bond[0], bond[1]} & affected:
                    continue
                self.assertTrue(pr.rosetta.core.conformation.is_disulfide_bond(after.conformation(), bond[0], bond[1]))
                retained += 1
            self.assertGreater(retained, 0)


if __name__ == '__main__':
    unittest.main()
