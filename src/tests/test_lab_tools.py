"""Tool adapters and the name-based registry stay independent of strategy."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

from lab import Lab
from lab.tools.base import ToolContext, ToolRequest, ToolResult
from lab.tools import lab_registry
from lab.tools.command import CommandTool
from lab.tools.registry import ToolRegistry
from lab.tools.science import _arguments, _find_result, science_registry
from lab.tools.service import ToolService


class FakeTool:
    name = "fake"
    description = "A deterministic fake tool."

    def run(self, request, context):
        return ToolResult(status="completed", outputs={"echo": request.payload.get("value")})


class ExplodingTool:
    name = "explode"
    description = "Always fails."

    def run(self, request, context):
        raise RuntimeError("tool exploded")


class ToolRegistryTests(unittest.TestCase):
    def test_register_describe_and_get(self):
        registry = ToolRegistry()
        tool = FakeTool()
        registry.register(tool)
        self.assertEqual(registry.names(), ("fake",))
        self.assertEqual(registry.get("fake"), tool)
        self.assertEqual(registry.describe(), [{
            "name": "fake", "description": "A deterministic fake tool."}])

    def test_duplicate_and_unknown_names_are_explicit(self):
        registry = ToolRegistry()
        registry.register(FakeTool())
        with self.assertRaisesRegex(ValueError, "already registered"):
            registry.register(FakeTool())
        with self.assertRaisesRegex(KeyError, "unknown tool"):
            registry.get("missing")

    def test_registry_can_replace_a_tool_explicitly(self):
        registry = ToolRegistry()
        registry.register(FakeTool())
        replacement = FakeTool()
        registry.register(replacement, replace=True)
        self.assertEqual(registry.get("fake"), replacement)

    def test_science_registry_exposes_one_atom_per_command(self):
        described = {item["name"]: item for item in science_registry().describe()}
        self.assertEqual(set(described),
                         {"inspect", "number", "design", "sample", "predict", "reward",
                          "doctor", "perturb"})
        self.assertIn("sequence(s)", described["design"]["description"])

    def test_predict_translates_repeated_sequences_without_new_fields(self):
        self.assertEqual(_arguments("predict", {"sequence": ["AAA", "CCC"]}),
                         ["--sequence", "AAA", "--sequence", "CCC"])
        self.assertEqual(_arguments("predict", {"sequence": "AAA"}), ["--sequence", "AAA"])
        with self.assertRaisesRegex(ValueError, "non-empty list"):
            _arguments("predict", {"sequence": []})

    def test_lab_registry_exposes_generation_and_evaluation_tools(self):
        registry = lab_registry()
        self.assertIn("boltzgen", registry.names())
        self.assertIn("design", registry.names())
        self.assertIn("reward", registry.names())

    def test_resumable_tool_result_is_found_in_the_latest_attempt(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "attempt-01").mkdir()
            (directory / "attempt-01/result.json").write_text("{}")
            (directory / "attempt-02").mkdir()
            (directory / "attempt-02/result.json").write_text("{}")
            self.assertEqual(_find_result(directory), directory / "attempt-02/result.json")


class CommandToolTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")
        self.context = ToolContext(workspace=self.lab.workspace,
                                   campaign=self.lab.campaign)

    def tearDown(self):
        self.temporary.cleanup()

    def tool(self, code, *, timeout=5.0):
        return CommandTool(
            name="python",
            description="Run a small Python program.",
            build_argv=lambda request, context: [sys.executable, "-c", code],
            timeout=timeout,
        )

    def test_success_records_artifacts_and_raw_result(self):
        result = self.tool("print('hello')").run(
            ToolRequest("inspect", {"value": 3}), self.context)
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.outputs["returncode"], 0)
        stdout = (self.root / result.outputs["stdout_path"]).read_text()
        self.assertEqual(stdout.strip(), "hello")
        self.assertEqual(len(result.artifacts), 3)
        for relative in result.artifacts:
            self.assertTrue((self.root / relative).is_file(), relative)
        record_path = next(item for item in result.artifacts if item.endswith("record.json"))
        record = json.loads((self.root / record_path).read_text())
        self.assertEqual(record["status"], "completed")
        self.assertEqual(record["request"]["action"], "inspect")

    def test_nonzero_exit_is_a_recorded_failure(self):
        result = self.tool("raise SystemExit(3)").run(ToolRequest("fail"), self.context)
        self.assertEqual(result.status, "failed")
        self.assertEqual(result.outputs["returncode"], 3)

    def test_timeout_is_a_recorded_failure(self):
        result = self.tool("import time; time.sleep(2)", timeout=0.05).run(
            ToolRequest("slow"), self.context)
        self.assertEqual(result.status, "failed")
        self.assertEqual(result.outputs["error"], "timeout")
        record_path = next(item for item in result.artifacts if item.endswith("record.json"))
        record = json.loads((self.root / record_path).read_text())
        self.assertEqual(record["error"], "timeout")

    def test_missing_executable_is_a_recorded_failure(self):
        tool = CommandTool(
            name="missing", description="missing",
            build_argv=lambda request, context: ["/definitely/not/a/command"])
        result = tool.run(ToolRequest("run"), self.context)
        self.assertEqual(result.status, "failed")
        self.assertIn("FileNotFoundError", result.outputs["error"])


class ToolServiceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")
        self.experiment = self.lab.start_experiment("inspect a structure")
        self.registry = ToolRegistry()
        self.registry.register(FakeTool())
        self.registry.register(ExplodingTool())

    def tearDown(self):
        self.temporary.cleanup()

    def test_successful_tool_run_is_in_experiment_memory(self):
        run = ToolService(self.lab, self.registry).run(
            "fake", "inspect", {"value": 9}, experiment_id=self.experiment.id)
        self.assertEqual(run.status, "completed")
        self.assertEqual(run.outputs, {"echo": 9})
        self.assertEqual(run.experiment_id, self.experiment.id)
        reopened = Lab.open(self.root)
        self.assertEqual(reopened.memory.tool_runs[run.id].request, {"value": 9})
        detail = reopened.memory.experiment_detail(self.experiment.id)
        self.assertEqual(detail["tool_runs"][0]["id"], run.id)

    def test_tool_exception_is_journaled_before_it_propagates(self):
        with self.assertRaisesRegex(RuntimeError, "tool exploded"):
            ToolService(self.lab, self.registry).run(
                "explode", "run", experiment_id=self.experiment.id)
        run = self.lab.memory.tool_runs_for(experiment_id=self.experiment.id)[0]
        self.assertEqual(run.status, "failed")
        self.assertEqual(run.error, "RuntimeError: tool exploded")

    def test_command_tool_artifacts_become_journal_evidence(self):
        command = CommandTool(
            name="python", description="python",
            build_argv=lambda request, context: [sys.executable, "-c", "print('ok')"])
        self.registry.register(command)
        run = ToolService(self.lab, self.registry).run(
            "python", "run", experiment_id=self.experiment.id)
        self.assertEqual(run.status, "completed")
        self.assertEqual(len(run.artifacts), 3)
        for relative in run.artifacts:
            self.assertTrue((self.root / relative).is_file())

    def test_science_inspect_runs_through_tool_service(self):
        (self.root / "seed.pdb").write_text(
            (Path(__file__).resolve().parents[2] / "targets/cfl1/seed-complex.pdb").read_text())
        run = ToolService(self.lab, science_registry()).run(
            "inspect", "inspect", {"structure": "seed.pdb"},
            experiment_id=self.experiment.id)
        self.assertEqual(run.status, "completed", run.outputs)
        sequences = run.outputs["summary"]["chain_sequences"]
        self.assertEqual(sorted(sequences), ["A", "B"])
        self.assertEqual(len(sequences["B"]), 114)
        self.assertEqual(run.tool, "inspect")


if __name__ == "__main__":
    unittest.main()
