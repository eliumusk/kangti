"""Evaluator protocol and a small orchestration layer.

The evaluator is fixed and replaceable. This service only binds evaluator results back
to the journal; it deliberately knows nothing about reward internals or agent strategy.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, Sequence

from .domain import Candidate, Evaluation


@dataclass(frozen=True)
class EvaluationResult:
    candidate_id: str
    status: str
    verdict: str | None = None
    failed_rules: tuple[str, ...] = ()
    checks: dict[str, Any] = field(default_factory=dict)
    artifacts: dict[str, Any] = field(default_factory=dict)


class Evaluator(Protocol):
    name: str

    def evaluate(self, candidates: Sequence[Candidate], *,
                 experiment_id: str | None = None) -> Sequence[EvaluationResult]:
        ...


class EvaluationService:
    def __init__(self, lab, evaluator: Evaluator):
        self.lab = lab
        self.evaluator = evaluator

    def evaluate(self, experiment_id: str, candidate_ids, *,
                 force: bool = False) -> list[Evaluation]:
        evaluations = self.lab.request_evaluations(
            experiment_id, candidate_ids, protocol=self.evaluator.name, reuse=not force)
        pending = [item for item in evaluations
                   if self.lab.memory.evaluations[item.id].status == "requested"]
        if pending:
            candidates = [self.lab.memory.candidates[item.candidate_id] for item in pending]
            try:
                results = list(self.evaluator.evaluate(
                    candidates, experiment_id=experiment_id))
                by_candidate = self._validate_results(pending, results)
            except Exception as exc:
                self._fail(pending, exc)
                raise
            for evaluation in pending:
                result = by_candidate[evaluation.candidate_id]
                self.lab.complete_evaluation(
                    evaluation.id,
                    status=result.status,
                    verdict=result.verdict,
                    failed_rules=result.failed_rules,
                    checks=result.checks,
                    artifacts=result.artifacts,
                )
        return [self.lab.memory.evaluations[item.id] for item in evaluations]

    @staticmethod
    def _validate_results(evaluations, results) -> dict:
        by_candidate = {}
        for result in results:
            if not isinstance(result, EvaluationResult):
                raise ValueError("evaluator returned a non-EvaluationResult value")
            if result.status not in ("completed", "failed"):
                raise ValueError(f"invalid evaluator status: {result.status}")
            if result.candidate_id in by_candidate:
                raise ValueError(f"duplicate evaluator result: {result.candidate_id}")
            by_candidate[result.candidate_id] = result
        expected = {item.candidate_id for item in evaluations}
        if set(by_candidate) != expected:
            missing = sorted(expected - set(by_candidate))
            extra = sorted(set(by_candidate) - expected)
            raise ValueError(f"evaluator coverage mismatch; missing={missing}, extra={extra}")
        return by_candidate

    def _fail(self, evaluations, error: Exception) -> None:
        for evaluation in evaluations:
            if self.lab.memory.evaluations[evaluation.id].status != "requested":
                continue
            self.lab.complete_evaluation(
                evaluation.id,
                status="failed",
                checks={"evaluator_error": f"{type(error).__name__}: {error}"},
            )
