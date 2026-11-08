import ast
import hashlib
import unittest
from pathlib import Path

from biology.geometry import PINNED_FUNCTIONS
from kernel.utils import read_json

ROOT = Path(__file__).resolve().parents[2]
GERMINAL = ROOT / "assets/sources/germinal"


class GerminalManifestTests(unittest.TestCase):
    """The pinned upstream files must match the manifest bit-for-bit.

    A local patch without a manifest update silently turns every live reward
    candidate incomplete (checksum mismatch swallowed per candidate). If a
    patch is intentional, bless it in manifest.json together with a patch note.
    """

    def test_manifest_hashes_match_disk(self):
        manifest = read_json(GERMINAL / "manifest.json")
        self.assertTrue(manifest["files"])
        for entry in manifest["files"]:
            path = GERMINAL / entry["path"]
            self.assertTrue(path.is_file(), entry["path"])
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(actual, entry["sha256"], entry["path"])

    def test_pinned_functions_present_in_upstream_ast(self):
        for relative, selected in PINNED_FUNCTIONS.items():
            tree = ast.parse((GERMINAL / relative).read_text())
            defined = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
            self.assertEqual(defined & selected, selected, relative)


if __name__ == "__main__":
    unittest.main()
