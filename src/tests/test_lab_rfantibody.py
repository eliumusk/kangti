"""Contract tests for the RFantibody adapter; GPU chains are smoke-tested."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lab.tools.rfantibody import _CONVERT_PROGRAM, _hotspots, _pipeline, _settings, _environment
from lab.tools.base import ToolContext
from lab import Lab


class RfantibodyContractTests(unittest.TestCase):
    def test_defaults_are_explicit(self):
        self.assertEqual(_settings({}), {
            "num_designs": 16, "seqs_per_struct": 4,
            "loops": "H1:7,H2:6,H3:5-13",
        })

    def test_payload_is_narrow(self):
        with self.assertRaisesRegex(ValueError, "unknown generate fields"):
            _settings({"protocol": "scfv"})
        with self.assertRaisesRegex(ValueError, "between 1 and 128"):
            _settings({"num_designs": 0})
        with self.assertRaisesRegex(ValueError, "between 1 and 8"):
            _settings({"seqs_per_struct": 9})

    def test_hotspots_come_from_the_campaign_target(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "campaign"
            lab = Lab.initialize(root, "arc-nl", "arc-nl-vhh-exploration")
            context = ToolContext(workspace=lab.workspace, campaign=lab.campaign)
            self.assertEqual(_hotspots(context), "A16,A13,A35")

    def test_pipeline_runs_the_three_stages_in_order(self):
        text = _pipeline(Path("/work/run-1"), Path("/repo/targets/x/target.pdb"),
                         "A16,A13", {"num_designs": 8, "seqs_per_struct": 2,
                                     "loops": "H1:7,H2:6,H3:5-13"})
        self.assertIn("set -euo pipefail", text)
        self.assertIn("rfdiffusion -t /repo/targets/x/target.pdb", text)
        self.assertIn("-n 8", text)
        self.assertIn("-h A16,A13", text)
        self.assertIn("hydra.run.dir=/work/run-1/hydra/rfdiffusion", text)
        self.assertIn("proteinmpnn -q /work/run-1/1_rfdiffusion.qv", text)
        self.assertIn("--output-quiver /work/run-1/2_proteinmpnn.qv", text)
        self.assertIn("rf2 -q /work/run-1/2_proteinmpnn.qv", text)
        self.assertLess(text.index("rfdiffusion"), text.index("proteinmpnn"))
        self.assertLess(text.index("proteinmpnn"), text.index("rf2"))
        self.assertIn("qvextract /work/run-1/3_rf2.qv -o ./final --force", text)

    def test_upstream_cli_uses_distinct_writable_run_roots(self):
        first = _environment('gpu', Path('/work/first'))
        second = _environment('gpu', Path('/work/second'))
        self.assertEqual(first['RFANTIBODY_ROOT'], '/work/first')
        self.assertEqual(second['RFANTIBODY_ROOT'], '/work/second')
        self.assertEqual(first['RFANTIBODY_SCRIPTS'], second['RFANTIBODY_SCRIPTS'])
        self.assertTrue(Path(first['RFANTIBODY_SCRIPTS'], 'proteinmpnn_interface_design.py').is_file())

    def test_conversion_rewrites_chains_and_restores_numbering(self):
        """The real conversion program on a real archived RF2 design."""
        source = Path("/data/fenyiliu/kangti/runs/archive/studies/smokes/rfantibody-smoke"
                      "/results/pdbs/rf2/samples_design_1_dldesign_0_best.pdb")
        if not source.is_file():  # pragma: no cover - archive must exist
            self.skipTest("archived rfantibody smoke output is unavailable")
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            request = directory / "request.json"
            results = directory / "results.json"
            target_sequence = _read_chain(source, "T")
            request.write_text(json.dumps({
                "target_sequence": target_sequence,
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
            converted = Path(outcome["output"])
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
            from biology.structures import pdb_sequences
            sequences = pdb_sequences(converted)
            self.assertEqual(sorted(sequences), ["A", "B"])
            self.assertEqual(sequences["A"], target_sequence)
            self.assertEqual(sequences["B"], _read_chain(source, "H"))


def _read_chain(path, chain_id):
    from Bio.PDB import PDBParser
    from Bio.Data.PDBData import protein_letters_3to1
    structure = PDBParser(QUIET=True).get_structure("x", str(path))
    chain = structure[0][chain_id]
    return "".join(protein_letters_3to1[r.resname]
                   for r in chain if r.resname in protein_letters_3to1)


if __name__ == "__main__":
    unittest.main()
