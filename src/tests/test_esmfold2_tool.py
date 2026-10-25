"""ESMFold2 tool tests: registration, CLI wiring, weight guard.

The predictor is an agent-side orthogonal second opinion (chai sibling):
score-only ESMFold2-Fast triage. It never writes evaluations.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


class EsmFold2RegistrationTests(unittest.TestCase):
    def test_registered_in_lab_registry(self):
        from lab.tools import lab_registry
        registry = lab_registry()
        names = registry.names()
        self.assertIn("esmfold2", names)
        self.assertIn("chai", names)  # sibling orthogonal predictor stays

    def test_action_surface_is_predict_only(self):
        from lab.tools.esmfold2 import EsmFold2Tool
        tool = EsmFold2Tool()
        self.assertEqual(list(tool.actions), ["predict"])
        self.assertIn("score-only", tool.actions["predict"]["description"])

    def test_run_requires_weights(self):
        # When weights are absent the tool must fail loudly with a clear
        # error rather than attempting a network download (HF offline rule).
        from lab.tools import esmfold2 as module
        tool = module.EsmFold2Tool()
        original = module.ESMFOLD2_WEIGHTS
        import tempfile
        with tempfile.TemporaryDirectory() as raw:
            try:
                module.ESMFOLD2_WEIGHTS = Path(raw) / "missing"
                with self.assertRaises(ValueError) as caught:
                    tool.run(
                        __import__("lab.tools.base", fromlist=["ToolRequest"]).ToolRequest(
                            "predict", {"structure": "x.pdb"}),
                        None)
                self.assertIn("weights missing", str(caught.exception))
            finally:
                module.ESMFOLD2_WEIGHTS = original

    def test_cli_parser_accepts_esmfold2(self):
        from lab.cli import parser
        args = parser().parse_args(["esmfold2", "--structure", "c.pdb"])
        self.assertEqual(args.command, "esmfold2")
        self.assertEqual(args.structure, "c.pdb")


if __name__ == "__main__":
    unittest.main()
