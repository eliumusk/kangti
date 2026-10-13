import tempfile
import unittest
from pathlib import Path

from biology.structures import pdb_sequences

LINES = [
    "ATOM      1  N   ALA A   1      11.104  12.207  10.354  1.00 20.00           N  ",
    "ATOM      2  CA  ALA A   1      12.104  12.207  10.354  1.00 20.00           C  ",
    "ATOM      3  C   ALA A   1      12.604  13.607  10.354  1.00 20.00           C  ",
    "ATOM      4  O   ALA A   1      12.104  14.507  10.354  1.00 20.00           O  ",
]


class StructureValidationTests(unittest.TestCase):
    def write(self, extra_b_chain=True, zero=False):
        lines = list(LINES)
        if zero:
            lines.append("ATOM      5  CB  ALA A   1       0.000   0.000   0.000  1.00 20.00           C  ")
        if extra_b_chain:
            for atom in ("N", "CA", "C", "O"):
                lines.append(f"ATOM      6  {atom:<4}GLY B   1      20.104  12.207  10.354  1.00 20.00           {atom[0]}  ")
        tmp = Path(tempfile.mkdtemp()) / "x.pdb"
        tmp.write_text("\n".join(lines) + "\nEND\n")
        return tmp

    def test_zero_coordinate_atom_rejected(self):
        with self.assertRaisesRegex(ValueError, "0,0,0"):
            pdb_sequences(self.write(zero=True))

    def test_two_chain_sequences(self):
        self.assertEqual(pdb_sequences(self.write()), {"A": "A", "B": "G"})


if __name__ == "__main__":
    unittest.main()
