"""The launcher only wires a campaign, prompt, credentials and Codex process."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from lab import Lab
from lab import launch
from settings import ROOT


class LabLaunchTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.task = Path(self.temporary.name) / "task.md"
        self.task.write_text("Inspect the seed and record one observation.")

    def tearDown(self):
        self.temporary.cleanup()

    def arguments(self, **overrides):
        values = {
            "root": self.root,
            "target": "cfl1",
            "site": "cfl1-vhh-exploration",
            "task": self.task,
            "history": [],
            "model": "test-model",
            "codex": None,
            "harness": "codex",
            "timeout_seconds": 30,
            "dry_run": False,
        }
        values.update(overrides)
        return mock.Mock(**values)

    def test_prompt_is_self_contained_and_command_is_installed(self):
        lab = launch.prepare_campaign(self.arguments())
        prompt = launch.build_prompt(lab, self.task.read_text())
        self.assertIn("Inspect the seed", prompt)
        self.assertIn("cfl1-vhh-exploration", prompt)
        self.assertIn("seed_binder_sequence", prompt)
        self.assertIn("inputs/seed-complex.pdb", prompt)
        self.assertIn("artifacts", prompt)

        seed = launch.install_seed(lab)
        self.assertTrue(seed.is_file())
        self.assertEqual(seed.relative_to(self.root).as_posix(), "inputs/seed-complex.pdb")

        command = launch.install_lab_command(self.root)
        result = subprocess.run([str(command), "status"], cwd=self.root,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["campaign"]["target"], "cfl1")

    def test_codex_does_not_enable_subagents(self):
        argv = launch.codex_argv(self.root, "test-model", ROOT / "fake-codex")
        self.assertNotIn("multi_agent", argv)
        self.assertIn("--output-last-message", argv)
        self.assertEqual(argv[-1], "-")

    def test_credentials_are_linked_not_copied(self):
        source = Path(self.temporary.name) / "codex-home"
        source.mkdir()
        (source / "auth.json").write_text('{"token":"secret"}')
        (source / "config.toml").write_text('model = "test"\n')
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(source)}):
            home = launch.prepare_codex_home(self.root)
        for name in ("auth.json", "config.toml"):
            self.assertTrue((home / name).is_symlink())
            self.assertEqual((home / name).resolve(), (source / name).resolve())

    def test_real_process_boundary_writes_launch_record(self):
        source = Path(self.temporary.name) / "codex-home"
        source.mkdir()
        (source / "auth.json").write_text("{}")
        (source / "config.toml").write_text("")
        fake = Path(self.temporary.name) / "fake-codex"
        fake.write_text(
            "#!/bin/sh\n"
            "out=''\n"
            "while [ $# -gt 0 ]; do\n"
            "  if [ \"$1\" = '--output-last-message' ]; then out=$2; shift 2; else shift; fi\n"
            "done\n"
            "cat > /dev/null\n"
            "printf 'final message\\n' > \"$out\"\n")
        fake.chmod(0o755)
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(source)}):
            code = launch.run(self.arguments(codex=fake))
        self.assertEqual(code, 0)
        record = json.loads((self.root / "launches/launch-001/launch.json").read_text())
        self.assertEqual(record["status"], "completed")
        self.assertEqual(record["model"], "test-model")
        self.assertEqual((self.root / "summary.md").read_text().strip(), "final message")
        self.assertTrue((self.root / "launches/launch-001/agent-console.jsonl").is_file())
        self.assertEqual(json.loads((self.root / "launch-latest.json").read_text())["status"],
                         "completed")
        reopened = Lab.open(self.root)
        self.assertEqual(reopened.campaign.site, "cfl1-vhh-exploration")


if __name__ == "__main__":
    unittest.main()
