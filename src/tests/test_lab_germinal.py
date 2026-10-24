"""Contract tests for the Germinal adapter; GPU runs are smoke-tested."""
import tempfile
import unittest
from pathlib import Path

from lab import Lab
from lab.tools.base import ToolContext
from lab.tools.germinal import _build_config_dir, _hotspot_residue, _settings

ROOT = Path(__file__).resolve().parents[2]


class GerminalContractTests(unittest.TestCase):
    def test_defaults_are_explicit(self):
        self.assertEqual(_settings({}), {"max_trajectories": 8,
                                         "max_passing_designs": 2})

    def test_payload_is_narrow(self):
        with self.assertRaisesRegex(ValueError, "unknown generate fields"):
            _settings({"structure_model": "af3"})
        with self.assertRaisesRegex(ValueError, "between 1 and 64"):
            _settings({"max_trajectories": 0})
        with self.assertRaisesRegex(ValueError, "between 1 and 16"):
            _settings({"max_passing_designs": 0})

    def test_hotspot_residue_resolves_letter_and_number(self):
        residue = _hotspot_residue(ROOT / "targets/cfl1/target.pdb", 133)
        self.assertRegex(residue, r"^[A-Z]\d+$")

    def test_build_config_dir_generates_target_and_pins_chai(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "campaign"
            lab = Lab.initialize(root, "arc-nl", "arc-nl-vhh-exploration")
            context = ToolContext(workspace=lab.workspace, campaign=lab.campaign)
            work = Path(temporary) / "work"
            work.mkdir()
            spec = {
                "hotspots": [16, 13, 35],
                "chain_sequences": {"A": "ACDE"},
            }
            _build_config_dir(work, context, spec,
                              ROOT / "targets/arc-nl/target.pdb", "exp_test")
            config = (work / "configs" / "config.yaml").read_text(encoding="utf-8")
            self.assertIn("target: arc-nl", config)
            target = (work / "configs" / "target" / "arc-nl.yaml").read_text(encoding="utf-8")
            self.assertIn("target_hotspots: \"A16,A13,A35\"", target)
            self.assertIn("hotspot_residue:", target)
            run = (work / "configs" / "run" / "vhh_pdl1.yaml").read_text(encoding="utf-8")
            self.assertIn('structure_model: "chai"', run)
            self.assertNotIn('structure_model: "protenix"', run)
            filters = list((work / "configs" / "filter").rglob("*.yaml"))
            self.assertTrue(filters, "filter configs must be copied")


if __name__ == "__main__":
    unittest.main()
