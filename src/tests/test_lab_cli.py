"""The CLI is the agent's thin, scriptable interface to the lab."""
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


def run_lab(root, *arguments):
    environment = dict(os.environ, PYTHONPATH=str(SRC))
    return subprocess.run(
        [sys.executable, "-m", "lab", "--root", str(root), *arguments],
        cwd=ROOT, env=environment, capture_output=True, text=True, timeout=60,
    )


class LabCliTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"

    def tearDown(self):
        self.temporary.cleanup()

    def invoke(self, *arguments):
        result = run_lab(self.root, *arguments)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_end_to_end_agent_workflow(self):
        initialized = self.invoke(
            "init", "--target", "cfl1", "--site", "site",
            "--metadata", json.dumps({"owner": "agent"}),
            "--context", json.dumps({"reward": "fixed-v2"}))
        self.assertTrue(Path(initialized["root"]).is_dir())
        config = json.loads((self.root / "lab.json").read_text())
        self.assertEqual(config["context"], {"reward": "fixed-v2"})

        (self.root / "pose.pdb").write_text("ATOM      1  CA  ALA A   1\n")
        candidate_input = self.root / "candidates.json"
        candidate_input.write_text(json.dumps([{
            "sequence": "ACDEFG", "structure_file": "pose.pdb",
            "origin": {"tool": "test"},
        }]))
        experiment = self.invoke("experiment", "start", "--hypothesis", "test it")
        candidate = self.invoke(
            "candidate", "register", "--experiment", experiment["id"],
            "--input", str(candidate_input))[0]
        self.assertTrue(candidate["structure_file"].startswith("artifacts/structures/"))

        evaluation = self.invoke(
            "evaluation", "request", "--experiment", experiment["id"],
            "--candidate", candidate["id"], "--protocol", "reward-v2")[0]
        self.assertEqual(evaluation["protocol"], "reward-v2")
        completed = self.invoke(
            "evaluation", "complete", "--id", evaluation["id"],
            "--status", "completed", "--verdict", "fail",
            "--failed-rule", "sc_rmsd", "--checks", json.dumps({"sc_rmsd": 2.5}))
        self.assertEqual(completed["failed_rules"], ["sc_rmsd"])
        listed = self.invoke("evaluation", "list", "--experiment", experiment["id"])
        self.assertEqual(len(listed), 1)

        self.invoke("observation", "add", "--experiment", experiment["id"],
                    "--text", "pose-driven failure", "--evidence", candidate["structure_file"])
        self.invoke("experiment", "close", "--id", experiment["id"],
                    "--conclusion", "switch pose source")
        detail = self.invoke("experiment", "show", "--id", experiment["id"])
        self.assertEqual(detail["root"], str(self.root.resolve()))
        self.assertEqual(detail["experiment"]["status"], "completed")
        self.assertEqual(detail["candidates"][0]["evaluations"][0]["verdict"], "fail")
        self.assertEqual(detail["observations"][0]["text"], "pose-driven failure")

        status = self.invoke("status")
        self.assertEqual(status["experiment_status"]["completed"], 1)
        self.assertEqual(status["evaluation_status"]["completed"], 1)

    def test_errors_are_machine_readable_and_nonzero(self):
        self.invoke("init", "--target", "cfl1", "--site", "site")
        result = run_lab(self.root, "experiment", "show", "--id", "exp-missing")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stderr)
        self.assertEqual(payload["status"], "error")
        self.assertIn("MemoryStateError", payload["error"])

    def test_science_tool_is_discoverable_and_journaled(self):
        self.invoke("init", "--target", "cfl1", "--site", "cfl1-vhh-exploration")
        shutil.copyfile(ROOT / "targets/cfl1/seed-complex.pdb", self.root / "seed.pdb")
        experiment = self.invoke("experiment", "start", "--hypothesis", "inspect seed")
        payload = self.root / "inspect.json"
        payload.write_text(json.dumps({"structure": "seed.pdb"}))
        listed = self.invoke("tool", "list")
        self.assertEqual({item["name"] for item in listed},
                         {"boltzgen", "builtin-science"})
        described = self.invoke("tool", "describe", "--name", "builtin-science")
        self.assertIn("inspect", described["actions"])
        run = self.invoke("tool", "run", "--name", "builtin-science", "--action", "inspect",
                          "--experiment", experiment["id"], "--input", str(payload))
        self.assertEqual(run["status"], "completed", run)
        self.assertEqual(len(run["outputs"]["summary"]["chain_sequences"]["B"]), 114)
        detail = self.invoke("experiment", "show", "--id", experiment["id"])
        self.assertEqual(detail["tool_runs"][0]["id"], run["id"])


if __name__ == "__main__":
    unittest.main()
