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

    def test_init_marks_a_test_campaign(self):
        initialized = self.invoke("init", "--target", "cfl1", "--site", "site",
                                  "--kind", "test")
        self.assertEqual(initialized["campaign"]["kind"], "test")
        reopened = self.invoke("status")
        self.assertEqual(reopened["campaign"]["target"], "cfl1")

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

    def test_science_commands_are_flat_and_journaled(self):
        self.invoke("init", "--target", "cfl1", "--site", "cfl1-vhh-exploration")
        shutil.copyfile(ROOT / "targets/cfl1/seed-complex.pdb", self.root / "seed.pdb")
        experiment = self.invoke("experiment", "start", "--hypothesis", "inspect seed")
        run = self.invoke("inspect", "--structure", "seed.pdb",
                          "--experiment", experiment["id"])
        self.assertEqual(run["status"], "completed", run)
        self.assertEqual(run["tool"], "inspect")
        self.assertEqual(len(run["outputs"]["summary"]["chain_sequences"]["B"]), 114)
        detail = self.invoke("experiment", "show", "--id", experiment["id"])
        self.assertEqual(detail["tool_runs"][0]["id"], run["id"])

    def test_predict_batch_preserves_order_and_journals_each_shard(self):
        import contextlib
        import io
        from types import SimpleNamespace
        from unittest import mock
        from lab import Lab
        from lab.cli import _atom, _predict

        lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")

        class FakeService:
            def __init__(self, lab, _registry):
                self.lab = lab

            def run(self, tool, action, payload, *, experiment_id=None):
                run = self.lab.start_tool_run(tool, action, payload, experiment_id=experiment_id)
                sequences = payload["sequence"]
                sequences = sequences if isinstance(sequences, list) else [sequences]
                if "BAD" in sequences:
                    return self.lab.complete_tool_run(run.id, status="failed", error="bad sequence")
                predictions = [{"sequence": sequence, "metrics": {"external_iptm": 0.8},
                                "artifacts": {"structure": str(self.lab.workspace.root / f"{sequence}.cif")},
                                "ranking": []} for sequence in sequences]
                result = predictions[0] if len(predictions) == 1 else {"predictions": predictions}
                result_path = Path("artifacts/science") / f"{run.id}.json"
                destination = self.lab.workspace.path(result_path)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(json.dumps(result))
                return self.lab.complete_tool_run(
                    run.id, status="completed",
                    outputs={"result_path": result_path.as_posix()})

        patches = (mock.patch("lab.cli.ToolService", FakeService),
                   mock.patch("lab.cli.load_config", return_value={"gpu_ids": [0, 1]}))
        with patches[0], patches[1], contextlib.redirect_stdout(io.StringIO()) as stdout:
            code = _predict(lab, SimpleNamespace(sequence=["AAA", "CCC", "GGG"], experiment=None))
        self.assertEqual(code, 0)
        rows = json.loads(stdout.getvalue())
        self.assertEqual([row["sequence"] for row in rows], ["AAA", "CCC", "GGG"])
        self.assertEqual(len(lab.memory.tool_runs), 2)
        self.assertTrue(all(row["status"] == "completed" for row in rows))
        self.assertTrue(all(row["metrics"]["external_iptm"] == 0.8 for row in rows))
        self.assertTrue(all(not Path(row["artifacts"]["structure"]).is_absolute() for row in rows))

        with patches[0], patches[1], contextlib.redirect_stdout(io.StringIO()) as stdout:
            code = _predict(lab, SimpleNamespace(sequence=["BAD", "AAA"], experiment=None))
        self.assertEqual(code, 1)
        rows = json.loads(stdout.getvalue())
        self.assertEqual([row["status"] for row in rows], ["failed", "completed"])
        self.assertEqual(rows[0]["error"], "bad sequence")

        with patches[0], patches[1], contextlib.redirect_stdout(io.StringIO()) as stdout:
            code = _atom(lab, SimpleNamespace(command="predict", sequence=["SINGLE"], experiment=None))
        self.assertEqual(code, 0)
        run = json.loads(stdout.getvalue())
        self.assertIsInstance(run, dict)
        self.assertEqual(run["request"]["sequence"], "SINGLE")

    def test_design_requires_exactly_one_of_sequence_or_input(self):
        self.invoke("init", "--target", "cfl1", "--site", "cfl1-vhh-exploration")
        result = run_lab(self.root, "design")
        self.assertEqual(result.returncode, 1)
        self.assertIn("exactly one", json.loads(result.stderr)["error"])


if __name__ == "__main__":
    unittest.main()
