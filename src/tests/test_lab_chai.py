"""Contract tests for the Chai-1 predictor adapter; GPU runs are smoke-tested."""
import tempfile
import unittest
from pathlib import Path

from lab import Lab
from lab.tools.base import ToolContext
from lab.tools.chai import ChaiTool


class ChaiContractTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")
        self.context = ToolContext(workspace=self.lab.workspace,
                                   campaign=self.lab.campaign)

    def tearDown(self):
        self.temporary.cleanup()

    def test_missing_structure_is_rejected_before_gpu(self):
        tool = ChaiTool()
        request = tool.run.__wrapped__ if hasattr(tool.run, "__wrapped__") else None
        with self.assertRaises(ValueError):
            from lab.tools.base import ToolRequest
            tool.run(ToolRequest("predict", {"structure": "missing.pdb"}),
                     self.context)

    def test_unknown_action_is_rejected(self):
        from lab.tools.base import ToolRequest
        with self.assertRaisesRegex(ValueError, "unknown chai action"):
            ChaiTool().run(ToolRequest("fold", {}), self.context)

    def test_seed_validation(self):
        from lab.tools.base import ToolRequest
        with self.assertRaises(ValueError):
            # negative seed rejected at the validation layer
            payload = {"structure": "seed.pdb", "seed": -1}
            tool = ChaiTool()
            (self.root / "seed.pdb").write_text("ATOM      1  CA  ALA A   1\n")
            tool.run(ToolRequest("predict", payload), self.context)
