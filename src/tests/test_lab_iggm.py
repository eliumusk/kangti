"""Contract tests for the IgGM adapter; GPU runs are smoke-tested."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lab.tools.base import ToolContext
from lab.tools.iggm import _CONVERT_PROGRAM, _fasta, _settings
from lab import Lab


class IggmContractTests(unittest.TestCase):
    def test_defaults_are_explicit(self):
        self.assertEqual(_settings({}), {
            "num_samples": 8, "temperature": 1.0, "region": "cdr3",
        })

    def test_payload_is_narrow(self):
        with self.assertRaisesRegex(ValueError, "unknown generate fields"):
            _settings({"epitope": [1, 2]})
        with self.assertRaisesRegex(ValueError, "between 1 and 32"):
            _settings({"num_samples": 0})
        with self.assertRaisesRegex(ValueError, "between 0.1 and 1.5"):
            _settings({"temperature": 2.0})
        with self.assertRaisesRegex(ValueError, "cdr3 or cdr-all"):
            _settings({"region": "framework"})

    def test_fasta_masks_only_the_requested_region(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "campaign"
            lab = Lab.initialize(root, "cfl1", "cfl1-vhh-exploration")
            context = ToolContext(workspace=lab.workspace, campaign=lab.campaign)
            spec = json.loads((Path(__file__).resolve().parents[2] /
                               "targets/cfl1/target.json").read_text(encoding="utf-8"))
            site = next(item for item in spec["targets"]
                        if item["id"] == "cfl1-vhh-exploration")
            binder = site["seed_binder_sequence"]

            cdr3 = _fasta(site, "cdr3")
            header, chain_h, _, chain_a = cdr3.splitlines()
            self.assertEqual(header, ">H")
            self.assertEqual(len(chain_h), len(binder))
            masked = [position for position in site["cdr3_positions"]
                      if chain_h[position - 1] == "X"]
            self.assertEqual(masked, site["cdr3_positions"])
            framework = [residue for residue in chain_h if residue != "X"]
            self.assertNotIn("X", framework)
            self.assertEqual(chain_a, site["chain_sequences"]["A"])

            all_cdr = _fasta(site, "cdr-all")
            _, chain_h_all, _, _ = all_cdr.splitlines()
            masked_all = [position for position in site["cdr_positions"]
                          if chain_h_all[position - 1] == "X"]
            self.assertEqual(masked_all, site["cdr_positions"])

    def test_conversion_rewrites_ha_chains_with_verification(self):
        source = Path("/data/fenyiliu/kangti/runs/archive/studies/smokes/iggm-smoke"
                      "/output/8q94_C_NA_A_0.pdb")
        if not source.is_file():  # pragma: no cover
            self.skipTest("archived iggm smoke output is unavailable")
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
            from Bio.PDB import PDBParser
            from Bio.Data.PDBData import protein_letters_3to1
            structure = PDBParser(QUIET=True).get_structure("x", str(source))
            antigen = "".join(protein_letters_3to1[r.resname]
                              for r in structure[0]["A"]
                              if r.resname in protein_letters_3to1)
            request = directory / "request.json"
            results = directory / "results.json"
            request.write_text(json.dumps({
                "target_sequence": antigen,
                "output": str(results),
                "designs": [{"pdb": str(source)}],
            }), encoding="utf-8")
            process = subprocess.run(
                [sys.executable, "-c", _CONVERT_PROGRAM, str(request)],
                capture_output=True, text=True, timeout=120,
                env={"PYTHONPATH": str(Path(__file__).resolve().parents[1]),
                     "PATH": "/usr/bin:/bin"})
            self.assertEqual(process.returncode, 0, process.stderr)
            outcome = json.loads(results.read_text(encoding="utf-8"))[0]
            self.assertEqual(outcome["status"], "completed", outcome)
            from biology.structures import pdb_sequences
            sequences = pdb_sequences(Path(outcome["output"]))
            self.assertEqual(sorted(sequences), ["A", "B"])
            self.assertEqual(sequences["A"], antigen)


if __name__ == "__main__":
    unittest.main()
