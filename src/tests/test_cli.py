"""End-to-end checks of the two commands a sub-agent is told to run.

These exercise the real interpreters, so they catch wiring mistakes that unit
tests on the helpers cannot: a tool that suddenly reserves a GPU, a lost
__main__ guard, a record written to the wrong place.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from settings import ROOT

SRC = ROOT / "src"


def run_cli(argv, cwd):
    environment = dict(os.environ, PYTHONPATH=str(SRC))
    return subprocess.run([sys.executable, *argv], cwd=cwd, env=environment,
                          capture_output=True, text=True, timeout=300)


class BuiltinToolTests(unittest.TestCase):
    def test_inspect_runs_end_to_end_and_records_the_call(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            shutil.copyfile(ROOT / "targets/pdl1/seed-complex.pdb", workspace / "seed-complex.pdb")
            result = run_cli([str(SRC / "tools.py"), "--target", "pdl1", "--workspace", str(workspace),
                              "inspect", "--output", "call-01", "--structure", "seed-complex.pdb"], cwd=ROOT)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            call = json.loads((workspace / "call-01" / "call.json").read_text())
            self.assertEqual(call["status"], "completed")
            self.assertEqual(call["tool"], "inspect")
            self.assertNotIn("gpu_index", call)  # inspect must not reserve a GPU
            self.assertTrue((workspace / "call-01" / "logs" / "process.json").is_file())
            outcome = json.loads((workspace / "call-01" / "result.json").read_text())
            self.assertEqual(sorted(outcome["chain_sequences"]), ["A", "B"])

    def test_failure_is_reported_without_a_traceback_on_stdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            result = run_cli([str(SRC / "tools.py"), "--target", "pdl1", "--workspace", str(workspace),
                              "inspect", "--output", "call-01", "--structure", "missing.pdb"], cwd=ROOT)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout.strip().splitlines()[-1])
            self.assertEqual(report["status"], "failed")
            self.assertIn("missing.pdb", report["error"])


class GeneratorTests(unittest.TestCase):
    def test_dry_run_prints_the_resolved_command_without_creating_anything(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            result = run_cli([str(SRC / "generate.py"), "--tool", "boltzgen",
                              "--workspace", str(workspace), "--output", "step-01", "--dry-run",
                              "--", "run", "design.yaml"], cwd=ROOT)
            self.assertEqual(result.returncode, 0, result.stderr)
            plan = json.loads(result.stdout)
            self.assertEqual(plan["argv"][-2:], ["--use_kernels", "false"])
            self.assertIn(str(ROOT / "assets/models/boltzgen"), plan["argv"])
            self.assertEqual(plan["gpu_memory_mb"], 24000)
            self.assertFalse((workspace / "step-01").exists())


if __name__ == "__main__":
    unittest.main()
