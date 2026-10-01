"""Campaign lifecycle fixtures; no biological or model results are simulated."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from kangti.records.inputs import file_hash
from kangti.io import read_json, write_json
from kangti.campaign.launch import prepare_series, run_series


class SeriesTests(unittest.TestCase):
    def run_fixture(self, root, outcome="completed", stop_reason=None, change_code=False):
        (root / "source.txt").write_text("fixture source")
        write_json(root / "series.json", {"name": "fixture", "campaign_config": "campaign.json",
                                          "repetitions": 3, "stop_when_planner_stops": True})
        manifest = {"commit": "fixture", "files": {"source.txt": file_hash(root / "source.txt")}}
        directory = prepare_series(root, "series.json", manifest)
        executions = []
        class FixtureCampaign:
            def __init__(self, root, config=None, run_dir=None, cancel=None):
                self.run_dir = Path(run_dir) if run_dir else root / "runs" / f"campaign-{len(executions)}"
                self.run_dir.mkdir(exist_ok=True)

            def execute(self):
                executions.append(self.run_dir)
                write_json(self.run_dir / "state.json", {"status": outcome, "elapsed_seconds": 1,
                                                        "stop_reason": stop_reason})
                if change_code:
                    (root / "source.txt").write_text("changed source")
        with patch("kangti.campaign.launch.Campaign", FixtureCampaign):
            state = run_series(root, directory)
            again = run_series(root, directory)
        self.assertEqual(state, again)
        return directory, state, executions

    def test_three_serial_campaigns_keep_snapshots_and_do_not_repeat_on_resume(self):
        with tempfile.TemporaryDirectory() as temp:
            directory, state, executed = self.run_fixture(Path(temp))
            self.assertEqual(state["status"], "completed")
            self.assertEqual(len(executed), 3)
            self.assertEqual(len(set(executed)), 3)
            self.assertTrue(all((run / "code-snapshot/source.txt").read_text() == "fixture source" for run in executed))
            self.assertEqual(len(read_json(directory / "state.json")["campaigns"]), 3)

    def test_failure_or_planner_stop_prevents_more_model_calls(self):
        for outcome, reason, expected in (("failed", None, "stopped_after_failure"),
                                           ("completed", "no useful hypothesis", "stopped_by_planner")):
            with self.subTest(outcome=outcome), tempfile.TemporaryDirectory() as temp:
                _, state, executed = self.run_fixture(Path(temp), outcome, reason)
                self.assertEqual(state["status"], expected)
                self.assertEqual(len(executed), 1)

    def test_changed_deployment_blocks_next_campaign(self):
        with tempfile.TemporaryDirectory() as temp:
            _, state, executed = self.run_fixture(Path(temp), change_code=True)
            self.assertEqual(state["status"], "failed")
            self.assertIn("Deployment changed", state["error"])
            self.assertEqual(len(executed), 1)
