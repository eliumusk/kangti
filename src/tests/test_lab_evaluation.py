"""Evaluation orchestration records both scientific and infrastructure outcomes."""
from pathlib import Path
import tempfile
import unittest

from lab import Lab
from lab.evaluation import EvaluationResult, EvaluationService


class PassingEvaluator:
    name = "test-reward-v1"

    def evaluate(self, candidates, *, experiment_id=None):
        return [EvaluationResult(
            candidate_id=candidate.id, status="completed", verdict="pass",
            checks={"score": 1.0}, artifacts={"report": "artifacts/report.json"})
            for candidate in candidates]


class RaisingEvaluator:
    name = "broken-evaluator"

    def evaluate(self, candidates, *, experiment_id=None):
        raise RuntimeError("reward process crashed")


class IncompleteEvaluator:
    name = "incomplete-evaluator"

    def evaluate(self, candidates, *, experiment_id=None):
        return []


class CountingEvaluator:
    name = "test-reward-v1"

    def __init__(self):
        self.calls = []

    def evaluate(self, candidates, *, experiment_id=None):
        self.calls.append([candidate.id for candidate in candidates])
        return [EvaluationResult(
            candidate_id=candidate.id, status="completed", verdict="pass",
            checks={"score": 1.0}, artifacts={"report": "artifacts/report.json"})
            for candidate in candidates]


class EvaluationServiceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "site")
        self.experiment = self.lab.start_experiment("evaluate one candidate")
        (self.root / "pose.pdb").write_text("ATOM\n")
        self.candidate = self.lab.register_candidates(self.experiment.id, [{
            "sequence": "ACDE", "structure_file": "pose.pdb",
        }])[0]

    def tearDown(self):
        self.temporary.cleanup()

    def test_successful_evaluation_is_closed_with_protocol(self):
        evaluations = EvaluationService(self.lab, PassingEvaluator()).evaluate(
            self.experiment.id, [self.candidate.id])
        self.assertEqual(len(evaluations), 1)
        self.assertEqual(evaluations[0].status, "completed")
        self.assertEqual(evaluations[0].verdict, "pass")
        self.assertEqual(evaluations[0].protocol, "test-reward-v1")
        self.assertEqual(Lab.open(self.root).memory.evaluations[
            evaluations[0].id].checks, {"score": 1.0})

    def test_evaluator_exception_marks_request_failed_and_propagates(self):
        with self.assertRaisesRegex(RuntimeError, "crashed"):
            EvaluationService(self.lab, RaisingEvaluator()).evaluate(
                self.experiment.id, [self.candidate.id])
        evaluation = self.lab.memory.evaluations_for(experiment_id=self.experiment.id)[0]
        self.assertEqual(evaluation.status, "failed")
        self.assertIn("RuntimeError: reward process crashed",
                      evaluation.checks["evaluator_error"])

    def test_incomplete_coverage_marks_request_failed(self):
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            EvaluationService(self.lab, IncompleteEvaluator()).evaluate(
                self.experiment.id, [self.candidate.id])
        evaluation = self.lab.memory.evaluations_for(experiment_id=self.experiment.id)[0]
        self.assertEqual(evaluation.status, "failed")
        self.assertIn("coverage mismatch", evaluation.checks["evaluator_error"])

    def test_retry_reuses_completed_evaluation(self):
        evaluator = CountingEvaluator()
        service = EvaluationService(self.lab, evaluator)
        first = service.evaluate(self.experiment.id, [self.candidate.id])
        second = service.evaluate(self.experiment.id, [self.candidate.id])
        self.assertEqual(first[0].id, second[0].id)
        self.assertEqual(second[0].status, "completed")
        self.assertEqual(evaluator.calls, [[self.candidate.id]])
        self.assertEqual(len(self.lab.memory.evaluations_for(
            experiment_id=self.experiment.id)), 1)

    def test_retry_reuses_pending_request(self):
        evaluator = CountingEvaluator()
        pending = self.lab.request_evaluations(
            self.experiment.id, [self.candidate.id], protocol=evaluator.name)[0]
        completed = EvaluationService(self.lab, evaluator).evaluate(
            self.experiment.id, [self.candidate.id])
        self.assertEqual(completed[0].id, pending.id)
        self.assertEqual(completed[0].status, "completed")
        self.assertEqual(evaluator.calls, [[self.candidate.id]])
        self.assertEqual(len(self.lab.memory.evaluations_for(
            experiment_id=self.experiment.id)), 1)

    def test_reevaluate_creates_a_new_request(self):
        evaluator = CountingEvaluator()
        service = EvaluationService(self.lab, evaluator)
        first = service.evaluate(self.experiment.id, [self.candidate.id])
        second = service.evaluate(
            self.experiment.id, [self.candidate.id], force=True)
        self.assertNotEqual(first[0].id, second[0].id)
        self.assertEqual(evaluator.calls, [
            [self.candidate.id], [self.candidate.id]])
        self.assertEqual(len(self.lab.memory.evaluations_for(
            experiment_id=self.experiment.id)), 2)

    def test_partial_retry_evaluates_only_missing_candidate(self):
        second = self.lab.register_candidates(self.experiment.id, [{
            "sequence": "ACDF", "structure_file": "pose.pdb",
        }])[0]
        evaluator = CountingEvaluator()
        service = EvaluationService(self.lab, evaluator)
        service.evaluate(self.experiment.id, [self.candidate.id])
        evaluations = service.evaluate(
            self.experiment.id, [self.candidate.id, second.id])
        self.assertEqual([item.candidate_id for item in evaluations],
                         [self.candidate.id, second.id])
        self.assertEqual(evaluator.calls, [[self.candidate.id], [second.id]])
        self.assertEqual(len(self.lab.memory.evaluations_for(
            experiment_id=self.experiment.id)), 2)


if __name__ == "__main__":
    unittest.main()
