"""End-to-end checks of the built-in science command.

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

from kernel.config import ROOT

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

    def test_design_batch_input_is_validated_before_any_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            batch = workspace / "batch.json"
            batch.write_text("[]")
            result = run_cli([str(SRC / "tools.py"), "--target", "pdl1", "--workspace", str(workspace),
                              "design", "--output", "call-01", "--input", "batch.json"], cwd=ROOT)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout.strip().splitlines()[-1])
            self.assertEqual(report["status"], "failed")
            self.assertIn("nonempty JSON array", report["error"])

    def test_design_rejects_both_sequence_and_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            batch = workspace / "batch.json"
            batch.write_text(json.dumps([{"sequence": "ACDE"}]))
            result = run_cli([str(SRC / "tools.py"), "--target", "pdl1", "--workspace", str(workspace),
                              "design", "--output", "call-01", "--sequence", "ACDE",
                              "--input", "batch.json"], cwd=ROOT)
            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout.strip().splitlines()[-1])
            self.assertIn("exactly one", report["error"])

if __name__ == "__main__":
    unittest.main()
