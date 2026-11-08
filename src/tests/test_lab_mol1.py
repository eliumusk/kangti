"""Contract tests for optional Mol-1 evidence; real CUDA execution is a separate smoke."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lab import Lab
from lab.cli import parser
from lab.registry import OPERATIONS
from lab.tools.base import ToolContext, ToolRequest
from lab.tools.mol1 import Mol1Tool, mol1_registry
from kernel.utils import write_json


class Mol1ContractTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")
        self.context = ToolContext(workspace=self.lab.workspace, campaign=self.lab.campaign)

    def tearDown(self):
        self.temporary.cleanup()

    def test_missing_structure_is_rejected_before_gpu(self):
        with self.assertRaisesRegex(ValueError, "structure is missing"):
            Mol1Tool().run(ToolRequest("predict", {"structure": "missing.pdb"}),
                           self.context)

    def test_unknown_action_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown mol1 action"):
            Mol1Tool().run(ToolRequest("fold", {}), self.context)

    def test_seed_validation(self):
        (self.root / "seed.pdb").write_text("ATOM\n")
        with self.assertRaisesRegex(ValueError, "nonnegative integer"):
            Mol1Tool().run(ToolRequest("predict", {"structure": "seed.pdb", "seed": -1}),
                           self.context)

    def test_tool_is_registered_in_agent_surface(self):
        self.assertIn("predict.mol1", OPERATIONS)
        args = parser().parse_args(["--root", str(self.root), "predict", "--method", "mol1", "--experiment", "exp-test",
                                    "--input", "struct-test", "--seed", "7"])
        self.assertEqual((args.method, args.seed), ("mol1", 7))

    def test_completed_result_is_journaled_without_creating_evaluation(self):
        (self.root / "seed.pdb").write_text("ATOM\n")

        def fake_step(root, directory, argv, **kwargs):
            kwargs["prepare"](directory)
            write_json(directory / "step.json", {"status": "completed"})
            write_json(directory / "result.json", {
                "summary": {"iptm": 0.7}, "metrics": {"ipsae": 0.6, "pdockq2": 0.4},
                "prediction": "prediction.pdb", "model": "mol-1-base",
                "model_version": "1.0.0", "seed": 7})
            return {"status": "completed"}, None

        with patch("lab.tools.mol1.step.run", side_effect=fake_step):
            run = Mol1Tool().run(ToolRequest("predict", {"structure": "seed.pdb", "seed": 7}), self.context)
        self.assertEqual(run.status, "completed")
        self.assertEqual(run.outputs["metrics"], {"ipsae": 0.6, "pdockq2": 0.4})
        self.assertEqual(run.outputs["model_version"], "1.0.0")
        self.assertEqual(self.lab.list("evaluation"), [])


if __name__ == "__main__":
    unittest.main()
