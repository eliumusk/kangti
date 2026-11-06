"""The launcher wires a campaign, prompt, credentials and agent process."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from lab import Lab
from lab import launch
from settings import ROOT, load_config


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
            "cold_start": False,
            "kind": "experiment",
            "model": "test-model",
            "codex": None,
            "harness": "codex",
            "timeout_seconds": 30,
            "compute_endpoint": None,
            "compute_token_file": None,
            "resident_models": None,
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

    def test_prompt_shows_budget_without_recommending_specific_models(self):
        lab = launch.prepare_campaign(self.arguments())
        prompt = launch.build_prompt(lab, self.task.read_text(), timeout_seconds=14400)
        self.assertIn('"timeout_seconds": 14400', prompt)
        self.assertIn('"full_evaluation_unique_candidates": "not_configured"', prompt)
        self.assertIn("有效独立通过数", prompt)
        self.assertNotIn("{{BUDGET_JSON}}", prompt)
        for name in ("`mol1`", "`chai`", "`boltzgen`", "`rfantibody`"):
            self.assertNotIn(name, prompt)

    def test_codex_does_not_enable_subagents(self):
        argv = launch.codex_argv(self.root, "test-model", ROOT / "fake-codex")
        self.assertNotIn("multi_agent", argv)
        self.assertIn("--output-last-message", argv)
        self.assertEqual(argv[-1], "-")

    def test_dsh_model_patch_selects_requested_model(self):
        patch = launch.dsh_model_patch(load_config()["runtime"], "glm-5.3")
        self.assertEqual(patch[1]["config"], {"provider": "deepseek", "model": "glm-5.3"})
        provider = patch[0]["config"]["providers"]["deepseek"]
        models = {entry["id"]: entry for entry in provider["models"]}
        self.assertEqual(models["glm-5.3"]["contextWindow"], 200000)
        self.assertEqual(models["deepseek-v4.1-flash-1017"]["contextWindow"], 1000000)
        self.assertIsNone(models["glm-5.3"]["reasoningEfforts"]["off"])
        qwen_patch = launch.dsh_model_patch(load_config()["runtime"], "qwen3.8-flash")
        self.assertEqual(qwen_patch[1]["config"]["model"], "qwen3.8-flash")
        with self.assertRaisesRegex(ValueError, "unknown DSH model"):
            launch.dsh_model_patch(load_config()["runtime"], "missing-model")

    def test_launch_freezes_experiment_or_test_kind(self):
        lab = launch.prepare_campaign(self.arguments())
        self.assertEqual(lab.campaign.kind, "experiment")
        test_root = Path(self.temporary.name) / "test-campaign"
        test_lab = launch.prepare_campaign(self.arguments(root=test_root, kind="test"))
        self.assertEqual(test_lab.campaign.kind, "test")
        with self.assertRaisesRegex(ValueError, "kind does not match"):
            launch.prepare_campaign(self.arguments(root=test_root, kind="experiment"))

    def test_prior_card_failure_is_not_silently_hidden(self):
        lab = launch.prepare_campaign(self.arguments())
        with mock.patch("lab.priors.prior_card", side_effect=ValueError("broken history")):
            with self.assertRaisesRegex(ValueError, "broken history"):
                launch.build_prompt(lab, self.task.read_text())

    def test_cold_start_omits_history_and_prior_card(self):
        lab = launch.prepare_campaign(self.arguments(cold_start=True))
        with mock.patch("lab.priors.prior_card") as prior_card:
            prompt = launch.build_prompt(lab, self.task.read_text())
        prior_card.assert_not_called()
        self.assertIn('"cold_start": true', prompt)
        self.assertIn('"history": []', prompt)
        self.assertNotIn("靶点先验卡", prompt)
        with self.assertRaisesRegex(ValueError, "cannot be combined"):
            launch.prepare_campaign(self.arguments(cold_start=True, history=[self.task]))

    def test_dsh_process_uses_generated_model_patch(self):
        fake_directory = Path(self.temporary.name) / "fake-bin"
        fake_directory.mkdir()
        fake = fake_directory / "dsh"
        fake.write_text("#!/bin/sh\ncat > /dev/null\nprintf 'final message\\n'\n")
        fake.chmod(0o755)
        path = str(fake_directory) + os.pathsep + os.environ["PATH"]
        with mock.patch.dict(os.environ, {"PATH": path}):
            code = launch.run(self.arguments(harness="dsh", model="glm-5.3",
                                             cold_start=True))
        self.assertEqual(code, 0)
        record = json.loads((self.root / "launches/launch-001/launch.json").read_text())
        self.assertEqual(record["model"], "glm-5.3")
        self.assertTrue(record["cold_start"])
        self.assertEqual(record["argv"][-1], "-")
        self.assertIn("--patch", record["argv"])
        patch = json.loads((self.root / record["model_patch"]).read_text())
        self.assertEqual(patch[1]["config"]["model"], "glm-5.3")
        self.assertEqual((self.root / "summary.md").read_text().strip(), "final message")

    def test_compute_configuration_is_forwarded_and_frozen(self):
        fake_directory = Path(self.temporary.name) / "fake-bin"
        fake_directory.mkdir()
        fake = fake_directory / "dsh"
        capture = Path(self.temporary.name) / "compute-env.txt"
        fake.write_text("#!/bin/sh\n"
                        "printf '%s\\n' \"$KANGTI_COMPUTE_ENDPOINT\" \"$KANGTI_RESIDENT_MODELS\" \"$KANGTI_POOL_FILE\" > \"$COMPUTE_CAPTURE\"\n"
                        "cat > /dev/null\nprintf 'final message\\n'\n")
        fake.chmod(0o755)
        token = Path(self.temporary.name) / "token"
        token.write_text("test-only-token")
        path = str(fake_directory) + os.pathsep + os.environ["PATH"]
        with mock.patch.dict(os.environ, {"PATH": path, "COMPUTE_CAPTURE": str(capture)}):
            code = launch.run(self.arguments(
                harness="dsh", model="glm-5.3", compute_endpoint="http://127.0.0.1:47651",
                compute_token_file=token, resident_models="mol1,esmfold2"))
        self.assertEqual(code, 0)
        record = json.loads((self.root / "launches/launch-001/launch.json").read_text())
        self.assertEqual(record["compute"]["endpoint"], "http://127.0.0.1:47651")
        self.assertEqual(record["compute"]["resident_models"], ["mol1", "esmfold2"])
        self.assertEqual(capture.read_text().splitlines(),
                         ["http://127.0.0.1:47651", "mol1,esmfold2", str(token)])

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
