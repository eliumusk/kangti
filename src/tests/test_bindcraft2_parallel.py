"""BindCraft2 multi-process campaigns share native claims, not duplicated work."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from lab import Lab
from lab.tools import bindcraft2 as module
from lab.tools.base import ToolContext, ToolRequest
from kernel.utils import write_json


class Bindcraft2ParallelTests(unittest.TestCase):
    def test_two_processes_share_one_campaign_and_materialize_once(self):
        with tempfile.TemporaryDirectory() as raw:
            lab = Lab.initialize(Path(raw) / "campaign", "cfl1", "cfl1-vhh-exploration")
            context = ToolContext(workspace=lab.workspace, campaign=lab.campaign)
            calls = []
            def fake_step(root, directory, argv, **kwargs):
                directory.mkdir(parents=True)
                if kwargs.get("prepare"):
                    kwargs["prepare"](directory)
                calls.append((directory, kwargs))
                settings = json.loads(Path(argv[-1]).read_text())
                project = Path(settings["project_folder"])
                project.mkdir(parents=True, exist_ok=True)
                write_json(project / "campaign_metadata.json", {"settings": settings})
                record = {"status": "completed", "started_at": "start",
                          "process": {"status": "completed"}}
                write_json(directory / "step.json", record)
                return record, directory

            with patch.object(module.step, "run", side_effect=fake_step), \
                 patch.object(module, "_materialize", side_effect=lambda context, directory, project, base: {
                     **base, "designs": [], "summary": {"accepted": 0}}) as materialize, \
                 patch.dict(module.os.environ, {"KANGTI_BINDCRAFT_PROCESSES": "2",
                                               "KANGTI_BINDCRAFT_WORKERS_PER_GPU": "2"}):
                result = module.Bindcraft2Tool().run(ToolRequest("design", {
                    "max_trajectories": 4, "final_designs": 1}), context)
            self.assertEqual(result.status, "completed")
            self.assertEqual(len(calls), 2)
            self.assertEqual(materialize.call_count, 1)
            settings = json.loads((lab.workspace.path(result.outputs["settings"])).read_text())
            self.assertEqual(settings["workers_per_gpu"], 2)
            self.assertEqual(settings["design_workers"], 2)
            record = json.loads(lab.workspace.path(result.outputs["step_record"]).read_text())
            self.assertEqual(record["status"], "completed")
            self.assertEqual(len(record["workers"]), 2)
            self.assertEqual(record["worker_processes"], 2)


if __name__ == "__main__":
    unittest.main()
