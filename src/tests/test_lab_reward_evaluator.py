"""RewardEvaluator binds the real science report shape to journaled evaluations."""
import json
from pathlib import Path
import tempfile
import threading
import unittest

from lab import Lab
from lab.domain import ToolRun
from lab.evaluation import EvaluationService
from lab.reward_evaluator import RewardEvaluator, _shards
from utils import now, write_json


class FakeRewardTools:
    def __init__(self, lab, *, pending_first=False, barrier=None):
        self.lab = lab
        self.pending_first = pending_first
        self.barrier = barrier
        self.lock = threading.Lock()
        self.calls = 0

    def run(self, tool_name, action, payload, *, experiment_id=None):
        with self.lock:
            self.calls += 1
            call_number = self.calls
        if self.barrier is not None:
            self.barrier.wait(timeout=5)
        result_path = self.lab.workspace.path(payload["output"]) / "result.json"
        candidate_ids = [item["id"] for item in json.loads(
            self.lab.workspace.path(payload["candidates"]).read_text())]
        pending = candidate_ids[1:] if self.pending_first and call_number == 1 else []
        completed = [item for item in candidate_ids if item not in pending]
        rows = [{
            "id": candidate_id, "status": "pass", "failed_rules": [],
            "checks": {"external_iptm": {"value": 0.8, "status": "pass"}},
        } for candidate_id in completed]
        write_json(result_path, {
            "reward_version": "test-v1", "passed_count": len(rows),
            "expected_count": len(candidate_ids), "submitted_count": len(rows),
            "complete_batch": not pending, "pending_candidates": pending,
            "failed_rule_counts": {}, "candidates": rows,
        })
        return ToolRun(
            id=f"toolrun-fake-{self.calls}", campaign_id=self.lab.campaign.id,
            tool=tool_name, action=action, created_at=now(), experiment_id=experiment_id,
            status="completed", completed_at=now(), request=payload,
            outputs={"result_path": result_path.relative_to(
                self.lab.workspace.root).as_posix()},
        )


class RewardEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration")
        self.experiment = self.lab.start_experiment("reward adapter")
        (self.root / "pose.pdb").write_text("ATOM\n")
        (self.root / "pose-2.pdb").write_text("ATOM      2  CA  ALA A   2\n")
        self.candidate = self.lab.register_candidates(self.experiment.id, [{
            "sequence": "ACDE", "structure_file": "pose.pdb",
        }, {
            "sequence": "ACDF", "structure_file": "pose-2.pdb",
        }])[0]

    def tearDown(self):
        self.temporary.cleanup()

    def test_reward_report_becomes_a_journaled_evaluation(self):
        tools = FakeRewardTools(self.lab)
        evaluations = EvaluationService(
            self.lab, RewardEvaluator(self.lab, tools)).evaluate(
                self.experiment.id, [self.candidate.id])
        self.assertEqual(evaluations[0].status, "completed")
        self.assertEqual(evaluations[0].verdict, "pass")
        self.assertEqual(evaluations[0].protocol, "fixed-reward[cfl1/cfl1-vhh-exploration]")
        self.assertIn("reward_report", evaluations[0].artifacts)

    def test_pending_reward_calls_resume_until_complete(self):
        tools = FakeRewardTools(self.lab, pending_first=True)
        evaluations = EvaluationService(
            self.lab, RewardEvaluator(self.lab, tools)).evaluate(
                self.experiment.id, [item.id for item in self.lab.memory.candidates_for(
                    self.experiment.id)])
        self.assertEqual(tools.calls, 2)
        self.assertEqual({item.verdict for item in evaluations}, {"pass"})

    def test_reward_is_split_across_parallel_gpu_calls_and_merged(self):
        tools = FakeRewardTools(self.lab, barrier=threading.Barrier(2))
        candidate_ids = [item.id for item in self.lab.memory.candidates_for(
            self.experiment.id)]
        evaluations = EvaluationService(
            self.lab, RewardEvaluator(self.lab, tools, max_parallel=2)).evaluate(
                self.experiment.id, candidate_ids)
        self.assertEqual(tools.calls, 2)
        self.assertEqual({item.verdict for item in evaluations}, {"pass"})
        request_paths = sorted(item.artifacts["candidate_request"] for item in evaluations)
        self.assertTrue(request_paths[0].endswith("-part-01.json"))
        self.assertTrue(request_paths[1].endswith("-part-02.json"))
        for relative in request_paths:
            self.assertTrue((self.root / relative).is_file())
        outputs = sorted(item.artifacts["reward_output"] for item in evaluations)
        self.assertTrue(outputs[0].endswith("/part-01"))
        self.assertTrue(outputs[1].endswith("/part-02"))
        reopened = Lab.open(self.root)
        journal_lines = (self.root / "journal.jsonl").read_text().splitlines()
        self.assertEqual(reopened.memory.events, len(journal_lines))

    def test_shards_are_balanced_and_cover_every_item_once(self):
        items = list(range(7))
        shards = _shards(items, 3)
        self.assertEqual([len(shard) for shard in shards], [3, 2, 2])
        self.assertEqual([item for shard in shards for item in shard], items)
        with self.assertRaisesRegex(ValueError, "shard count"):
            _shards(items, 0)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            RewardEvaluator(self.lab, FakeRewardTools(self.lab), max_parallel=0)


if __name__ == "__main__":
    unittest.main()
