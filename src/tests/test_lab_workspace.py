"""Workspace layout, path safety and content-addressed structures."""
import json
from pathlib import Path
import tempfile
import unittest

from lab.domain import Campaign
from lab.workspace import Workspace, WorkspaceError


def campaign():
    return Campaign(id="campaign-test", target="cfl1", site="site",
                    created_at="2026-01-01T00:00:00Z")


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"

    def tearDown(self):
        self.temporary.cleanup()

    def test_initialize_and_open(self):
        workspace = Workspace.initialize(self.root, campaign(), {"reward": "v2"})
        self.assertTrue(workspace.config_path.is_file())
        self.assertTrue(workspace.journal_path.is_file())
        self.assertTrue(workspace.artifacts_dir.is_dir())
        self.assertEqual(workspace.campaign().id, "campaign-test")
        self.assertEqual(workspace.campaign().kind, "experiment")
        self.assertEqual(workspace.context(), {"reward": "v2"})
        self.assertEqual(Workspace.open(self.root).root, self.root.resolve())

    def test_campaign_kind_is_validated(self):
        with self.assertRaisesRegex(ValueError, "Unsupported campaign kind"):
            Campaign(id="campaign-test", target="cfl1", site="site",
                     created_at="2026-01-01T00:00:00Z", kind="unknown")

    def test_initialize_refuses_a_non_empty_directory(self):
        self.root.mkdir()
        (self.root / "existing.txt").write_text("keep me")
        with self.assertRaises(WorkspaceError):
            Workspace.initialize(self.root, campaign())

    def test_open_refuses_a_directory_that_is_not_a_campaign(self):
        self.root.mkdir()
        with self.assertRaises(WorkspaceError):
            Workspace.open(self.root)

    def test_open_refuses_a_partial_workspace(self):
        workspace = Workspace.initialize(self.root, campaign())
        workspace.artifacts_dir.rmdir()
        with self.assertRaises(WorkspaceError):
            Workspace.open(self.root)

    def test_open_rejects_a_malformed_config(self):
        workspace = Workspace.initialize(self.root, campaign())
        workspace.config_path.write_text(json.dumps({"campaign": {}, "context": {}}))
        with self.assertRaises(WorkspaceError):
            Workspace.open(self.root)

    def test_paths_cannot_escape_the_workspace(self):
        workspace = Workspace.initialize(self.root, campaign())
        with self.assertRaises(ValueError):
            workspace.path("../outside.pdb")
        with self.assertRaises(ValueError):
            workspace.path("/tmp/outside.pdb")
        with self.assertRaises(ValueError):
            workspace.artifact("../outside.pdb")

    def test_freeze_structure_is_content_addressed_and_idempotent(self):
        workspace = Workspace.initialize(self.root, campaign())
        source = self.root / "design.PDB"
        source.write_text("ATOM      1  CA  ALA A   1\n")
        sha256, relative = workspace.freeze_structure(source)
        frozen = self.root / relative
        self.assertEqual(relative, f"artifacts/structures/{sha256}.pdb")
        self.assertEqual(frozen.read_text(), source.read_text())
        self.assertEqual(workspace.freeze_structure(source), (sha256, relative))

    def test_freeze_structure_rejects_unsupported_suffixes(self):
        workspace = Workspace.initialize(self.root, campaign())
        source = self.root / "design.txt"
        source.write_text("not a structure")
        with self.assertRaises(ValueError):
            workspace.freeze_structure(source)

    def test_freeze_structure_detects_a_corrupt_existing_artifact(self):
        workspace = Workspace.initialize(self.root, campaign())
        source = self.root / "design.pdb"
        source.write_text("ATOM\n")
        sha256, relative = workspace.freeze_structure(source)
        (self.root / relative).write_text("tampered\n")
        with self.assertRaises(WorkspaceError):
            workspace.freeze_structure(source)


if __name__ == "__main__":
    unittest.main()
