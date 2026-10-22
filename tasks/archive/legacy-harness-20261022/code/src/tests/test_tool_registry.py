"""The registry is the only place tool invocation details may live."""
from pathlib import Path
import os
import tempfile
import unittest

from settings import ROOT
from tool_registry import (TOOLS, RF_STAGES, command, cwd, entry, environment,
                           prepare, validate)


class RegistryTests(unittest.TestCase):
    def test_every_tool_is_fully_specified(self):
        for name, spec in TOOLS.items():
            self.assertTrue(spec["entry"], name)
            self.assertTrue(spec["capability"], name)
            self.assertTrue(spec["notes"], name)
            self.assertIsInstance(spec["gpu_memory_mb"], int, name)
            self.assertGreater(spec["gpu_memory_mb"], 0, name)
            self.assertTrue(spec["requires"], name)
            for subcommand, groups in spec.get("defaults", {}).items():
                for tokens in groups:
                    self.assertGreaterEqual(len(tokens), 1, f"{name}/{subcommand}")
                    self.assertTrue(tokens[0].startswith("-"), tokens[0])

    def test_installed_generators_are_present(self):
        for name in TOOLS:
            self.assertTrue(entry(ROOT, name), name)
            validate(ROOT, name)

    def test_stage_is_rfantibody_only(self):
        self.assertEqual(Path(entry(ROOT, "rfantibody", "rf2")[0]).name, "rf2")
        with self.assertRaises(ValueError):
            entry(ROOT, "boltzgen", "rf2")
        with self.assertRaises(ValueError):
            entry(ROOT, "rfantibody", "bogus")

    def test_boltzgen_defaults_follow_the_subcommand(self):
        check = command(ROOT, "boltzgen", ["check", "design.yaml"])
        self.assertIn("--cache", check)
        self.assertNotIn("--use_kernels", check)
        run = command(ROOT, "boltzgen", ["run", "design.yaml"])
        self.assertIn("--use_kernels", run)
        self.assertEqual(run[run.index("--use_kernels") + 1], "false")

    def test_provided_flags_are_not_duplicated(self):
        argv = command(ROOT, "boltzgen", ["run", "d.yaml", "--cache", "/elsewhere"],
                       directory="/tmp/step")
        self.assertEqual(argv.count("--cache"), 1)
        self.assertIn("/elsewhere", argv)

    def test_rfantibody_hydra_directory_is_pinned_to_the_step(self):
        argv = command(ROOT, "rfantibody", ["-t", "t.pdb"], stage="rfdiffusion",
                       directory="/tmp/step")
        self.assertIn("hydra.run.dir=/tmp/step/hydra/rfdiffusion", argv)
        self.assertIn("--no-trajectory", argv)
        self.assertNotIn("hydra.run.dir", argv[argv.index("-t")])

    def test_entries_resolve_without_leaving_the_mounted_tree(self):
        """A generator entry must not depend on a home directory.

        The agent container mounts the project read-only and nothing else, so an interpreter
        that resolves through `$HOME` runs fine on the control host and dies inside the
        container with `FileNotFoundError`. iggm and mber both shipped that way and produced
        nothing for a day: every launch failed at exec, not at the model.
        """
        for name in TOOLS:
            for part in entry(ROOT, name):
                seen = []
                current = Path(part)
                while current.is_symlink():
                    target = Path(os.readlink(current))
                    seen.append(str(current))
                    current = target if target.is_absolute() else current.parent / target
                for link in seen + [str(current)]:
                    self.assertNotEqual(
                        Path(link).parts[1:2], ("home",),
                        f"{name} entry resolves through a home directory: {link}")

    def test_validation_rejects_a_root_without_the_installed_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                validate(tmp, "boltzgen")

    def test_iggm_runs_from_the_workspace_and_links_its_weights(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            self.assertEqual(cwd("iggm", work, work / "step"), work)
            self.assertEqual(cwd("boltzgen", work, work / "step"), work / "step")
            prepare(ROOT, work, work / "step", "iggm", None)
            link = work / "checkpoints"
            self.assertTrue(link.is_symlink())
            self.assertEqual(link.resolve(), (ROOT / "assets/models/iggm/checkpoints").resolve())

    def test_environment_isolates_the_scientific_stack(self):
        env = environment(ROOT, "boltzgen", "GPU-abc")
        self.assertEqual(env["CUDA_VISIBLE_DEVICES"], "GPU-abc")
        self.assertEqual(env["HF_HUB_OFFLINE"], "1")
        self.assertNotIn("PYTHONPATH", env)
        self.assertTrue(env["PATH"].startswith(str(ROOT / "assets/envs/boltzgen/bin")))


if __name__ == "__main__":
    unittest.main()
