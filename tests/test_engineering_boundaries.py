"""Fault recovery, extensibility and release-layout contracts (no model calls)."""
import argparse
import ast
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from kangti.io import read_json, write_json, resource_path, inside
from kangti.runtime.budget import RunBudget
from kangti.runtime.process import run_process
from kangti.runtime.container import docker_command
from kangti.campaign.methods import prepare_submission
from kangti.tools.registry import Tool, TOOLS, register, add_parser

ROOT = Path(__file__).resolve().parents[1]


class EngineeringBoundaries(unittest.TestCase):
    def test_crash_resume_never_renews_wall_budget(self):
        with patch("kangti.runtime.budget.time.time", return_value=200):
            state = {"status": "running", "elapsed_seconds": 10,
                     "last_started_at": datetime.fromtimestamp(150, timezone.utc).isoformat()}
            first = RunBudget(state, 100)
            self.assertAlmostEqual(first.remaining(), 40, delta=.1)
            self.assertEqual(state["deadline_unix"], 240)
        with patch("kangti.runtime.budget.time.time", return_value=250):
            resumed = RunBudget(state, 100)
            self.assertEqual(resumed.remaining(), 0)

    def test_timeout_reaches_nested_computation_even_if_it_ignores_term(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            child = d / "child.py"
            child.write_text("import os,signal,time\nfrom pathlib import Path\n"
                "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                f"Path({str(d / 'child.pid')!r}).write_text(str(os.getpid()))\ntime.sleep(30)\n")
            parent = d / "parent.py"
            parent.write_text("import sys\n" + f"sys.path.insert(0, {str(ROOT)!r})\n"
                "from kangti.runtime.process import run_process\n"
                f"run_process({[sys.executable, str(child)]!r}, {tmp!r}, {str(d/'inner')!r}, 60)\n")
            pid = None
            try:
                result = run_process([sys.executable, str(parent)], tmp, d / "outer", 1)
                pid = int((d / "child.pid").read_text())
                self.assertEqual(result["status"], "timeout")
                with self.assertRaises(ProcessLookupError):
                    os.kill(pid, 0)
                self.assertEqual(read_json(d / "inner/process.json")["status"], "cancelled")
            finally:
                if pid:
                    try:
                        os.killpg(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass

    def test_replay_cannot_silently_replace_declared_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp); work = d / "attempt/work"; work.mkdir(parents=True)
            (work / "workflow.py").write_text("# fixture\n")
            write_json(work / "parameters.json", {})
            write_json(work / "pipeline.json", {"schema_version": 1, "name": "fixture", "version": "1",
                "method": "fixture", "change_summary": "fixture", "entrypoint": "workflow.py",
                "parameters": "parameters.json", "files": ["workflow.py", "parameters.json"]})
            write_json(work / "candidates.json", [{"id": "candidate", "sequence": "AAAA"}])
            replay = d / "replay"; write_json(replay / "candidates.json", [{"id": "candidate", "sequence": "CCCC"}])
            with patch("kangti.campaign.methods.replay_exploration", return_value={"workspace": str(replay)}):
                with self.assertRaisesRegex(ValueError, "identities/sequences"):
                    prepare_submission(d, {"exploration": {"replay_timeout_seconds": 1}}, work.parent,
                        {"pipeline_file": "pipeline.json", "candidates_file": "candidates.json"}, {}, 1, {}, None, None, {})

    def test_registered_tool_gets_cli_and_resource_policy_without_engine_changes(self):
        name = "fixture-adapter"
        try:
            register(Tool(name, "fixture", (("--input", {"required": True}),), expensive=True,
                          handler="tests.fixtures.adapter:run"))
            parser = argparse.ArgumentParser(); add_parser(parser.add_subparsers(dest="command"))
            args = parser.parse_args(["tools", name, "--input", "input.json", "--output", "out"])
            self.assertEqual(args.input, "input.json")
            self.assertTrue(TOOLS[args.tool].expensive)
            with self.assertRaises(ValueError):
                register(TOOLS[name])
        finally:
            TOOLS.pop(name, None)

    def test_release_shared_store_links_do_not_relax_workspace_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve(); release = base / "releases/v1"; release.mkdir(parents=True)
            (base / "shared/env").mkdir(parents=True); (base / "shared/env/model").write_text("fixture")
            (release / "shared").symlink_to(base / "shared", target_is_directory=True)
            self.assertEqual(resource_path(release, "shared/env/model"), base / "shared/env/model")
            with self.assertRaises(ValueError):
                inside(release, "shared/env/model")
            with self.assertRaises(ValueError):
                resource_path(release, "shared/../outside")

    def test_production_layers_do_not_import_research_or_campaign_infrastructure(self):
        for p in (ROOT / "kangti").rglob("*.py"):
            for node in ast.walk(ast.parse(p.read_text())):
                names = [node.module or ""] if isinstance(node, ast.ImportFrom) else (
                    [n.name for n in node.names] if isinstance(node, ast.Import) else [])
                for name in names:
                    self.assertFalse(name.startswith(("research", "tests", "scripts")), (p, name))
                    if p.relative_to(ROOT).parts[1] in ("runtime", "scoring", "tools", "records", "agents"):
                        self.assertFalse(name.startswith("kangti.campaign"), (p, name))
