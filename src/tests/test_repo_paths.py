"""Repository-pinned asset paths must survive symlinked worktree assets.

`inside` guards untrusted artifact paths by resolving symlinks, so a dev
worktree that shares `assets/` through a symlink makes every pinned AF3
interpreter, model weight and jax cache "escape" the root. Repository paths
(config.toml / manifests) are pinned by git, not chosen by the agent, so they
resolve through `repo_path` instead.
"""
import hashlib
import tempfile
import unittest
from pathlib import Path

from kernel.utils import inside, repo_path, verified_file


class RepoPathTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "repo"
        self.shared = Path(self.temporary.name) / "shared-assets"
        (self.shared / "envs" / "af3" / "bin").mkdir(parents=True)
        (self.shared / "envs" / "af3" / "bin" / "python").write_bytes(b"pinned interpreter\n")
        self.root.mkdir(parents=True)
        (self.root / "assets").symlink_to(self.shared)

    def tearDown(self):
        self.temporary.cleanup()

    def test_repo_path_joins_without_resolving_symlinks(self):
        path = repo_path(self.root, "assets/envs/af3/bin/python")
        self.assertEqual(path, self.root / "assets/envs/af3/bin/python")
        self.assertTrue(path.is_file())

    def test_inside_still_rejects_symlink_escape_as_artifact_guard(self):
        with self.assertRaisesRegex(ValueError, "leaves its workspace"):
            inside(self.root, "assets/envs/af3/bin/python")

    def test_repo_path_rejects_absolute_paths(self):
        with self.assertRaisesRegex(ValueError, "must be relative"):
            repo_path(self.root, "/etc/passwd")

    def test_verified_file_checks_content_through_the_symlink(self):
        content = (self.shared / "envs" / "af3" / "bin" / "python").read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        (self.shared / "models" / "af3").mkdir(parents=True)
        (self.shared / "models" / "af3" / "weights.bin").write_bytes(content)
        entry = {"path": "assets/models/af3/weights.bin", "sha256": digest}
        path = verified_file(self.root, entry)
        self.assertTrue(path.is_file())
        bad = {"path": "assets/models/af3/weights.bin", "sha256": "0" * 64}
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            verified_file(self.root, bad)


if __name__ == "__main__":
    unittest.main()
