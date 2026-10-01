import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
import shutil
from unittest.mock import patch
import hashlib

from kangti.io import lock, read_json, write_json
from kangti.runtime.releases import install, activate, verify_deployment


class ReleaseTests(unittest.TestCase):
    def test_switch_keeps_active_run_pinned_and_rejects_mutable_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            project, archive, manifest = self.fixture(Path(tmp).resolve())
            first = install(project, archive)
            with patch("kangti.runtime.releases.subprocess.check_output", return_value=""):
                activate(project, first)
            second = first.parent / ("b" * 12)
            shutil.copytree(first, second, symlinks=True)
            write_json(second / "deployment-manifest.json", manifest | {"commit": "b" * 40})
            run = project / "runs/active"; run.mkdir()
            with lock(run / ".runner.lock"):
                with self.assertRaisesRegex(ValueError, "no fixed release"):
                    activate(project, second)
                write_json(run / "execution.json", {"source_root": str(project / "current"), "commit": manifest["commit"]})
                with self.assertRaisesRegex(ValueError, "concrete installed release"):
                    activate(project, second)
                write_json(run / "execution.json", {"source_root": str(first), "commit": manifest["commit"]})
                with patch("kangti.runtime.releases.subprocess.check_output", side_effect=["container", json.dumps([
                    {"Source": str(project / "current/kangti")}])]):
                    with self.assertRaisesRegex(ValueError, "mutable project paths"):
                        activate(project, second)
                with patch("kangti.runtime.releases.subprocess.check_output", side_effect=["container", json.dumps([
                    {"Source": str(first / "kangti")}, {"Source": str(project / "shared")},
                    {"Source": str(run)}])]):
                    record = activate(project, second)
                self.assertEqual(record["pinned_active_runs"], ["active"])
                self.assertEqual((project / "current").resolve(), second)
                self.assertEqual(Path(read_json(run / "execution.json")["source_root"]), first)
                verify_deployment(first, manifest)

    def fixture(self, base):
        project = base / "project"; project.mkdir()
        for name in ("runs", "shared", "toolchain"):
            (project / name).mkdir()
        files = {"README.md": b"new release\n", "kangti/__init__.py": b"# release\n"}
        manifest = {"commit": "a" * 40, "files": {p: hashlib.sha256(v).hexdigest() for p,v in files.items()}}
        files["deployment-manifest.json"] = json.dumps(manifest).encode()
        archive = base / "release.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            for name, raw in files.items():
                info = tarfile.TarInfo(name); info.size = len(raw); tar.addfile(info, io.BytesIO(raw))
        return project, archive, manifest

    def test_install_is_idempotent_but_rejects_modified_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            project, archive, manifest = self.fixture(Path(tmp).resolve())
            release = install(project, archive)
            self.assertEqual((release / "shared").resolve(), project / "shared")
            self.assertEqual(install(project, archive), release)
            (release / "README.md").write_text("tampered")
            with self.assertRaisesRegex(ValueError, "Deployment changed"):
                install(project, archive)

    def test_activation_preserves_legacy_source_and_refuses_active_runner(self):
        with tempfile.TemporaryDirectory() as tmp:
            project, archive, manifest = self.fixture(Path(tmp).resolve())
            release = install(project, archive)
            (project / "README.md").write_text("legacy source")
            (project / "runs/existing").mkdir()
            (project / "runs/existing/evidence.json").write_text("old experiment")
            with lock(project / "runs/existing/.runner.lock"):
                with self.assertRaises(BlockingIOError):
                    activate(project, release)
            self.assertEqual((project / "README.md").read_text(), "legacy source")
            with patch("kangti.runtime.releases.subprocess.check_output", return_value=""):
                record = activate(project, release)
            archived = Path(record["legacy_archive"])
            self.assertEqual((archived / "README.md").read_text(), "legacy source")
            self.assertEqual((project / "README.md").read_text(), "new release\n")
            self.assertEqual((project / "runs/existing/evidence.json").read_text(), "old experiment")
            self.assertEqual((project / "current").resolve(), release)
            self.assertTrue(read_json(archived / "archive-manifest.json")["files"])
            verify_deployment(release, manifest)
