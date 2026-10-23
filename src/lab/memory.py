"""Read model rebuilt from the append-only journal.

Memory is deliberately a projection, not another writer. It can be replayed from disk at
any time; a future SQLite or semantic index can implement the same query surface without
changing the journal or the agent-facing facade.
"""
from __future__ import annotations

from dataclasses import asdict, replace
from typing import Any

from .domain import (
    EVALUATION_COMPLETED,
    EVALUATION_FAILED,
    EVALUATION_REQUESTED,
    EXPERIMENT_ABANDONED,
    EXPERIMENT_COMPLETED,
    EXPERIMENT_RUNNING,
    EXPERIMENT_STATUSES,
    TOOL_COMPLETED,
    TOOL_FAILED,
    TOOL_RUNNING,
    Candidate,
    Evaluation,
    Experiment,
    Observation,
    ToolRun,
)


class MemoryStateError(RuntimeError):
    """The journal cannot be projected into a consistent state."""


class CampaignMemory:
    def __init__(self, campaign):
        self.campaign = campaign
        self.experiments: dict[str, Experiment] = {}
        self.candidates: dict[str, Candidate] = {}
        self.evaluations: dict[str, Evaluation] = {}
        self.observations: dict[str, Observation] = {}
        self.tool_runs: dict[str, ToolRun] = {}
        self.candidate_experiments: dict[str, set[str]] = {}
        self.events = 0

    @classmethod
    def load(cls, workspace) -> "CampaignMemory":
        memory = cls(workspace.campaign())
        for event in workspace.journal().read():
            memory.apply(event)
        return memory

    def apply(self, event: dict) -> None:
        kind = event.get("type")
        data = event.get("data")
        try:
            if kind == "experiment_started":
                self._experiment_started(data)
            elif kind == "candidate_registered":
                self._candidate_registered(data)
            elif kind == "evaluation_requested":
                self._evaluation_requested(data)
            elif kind == "evaluation_completed":
                self._evaluation_completed(data)
            elif kind == "observation_recorded":
                self._observation_recorded(data)
            elif kind == "experiment_completed":
                self._experiment_completed(data)
            elif kind == "tool_started":
                self._tool_started(data)
            elif kind == "tool_completed":
                self._tool_completed(data)
            else:
                raise MemoryStateError(f"unknown journal event type: {kind}")
        except MemoryStateError:
            raise
        except (KeyError, TypeError, ValueError) as exc:
            raise MemoryStateError(f"invalid {kind} event: {exc}") from exc
        self.events += 1

    def _experiment_started(self, data: dict) -> None:
        experiment = _experiment(data["experiment"])
        self._check_campaign(experiment.campaign_id, "experiment")
        if experiment.id in self.experiments:
            raise MemoryStateError(f"duplicate experiment: {experiment.id}")
        self.experiments[experiment.id] = experiment

    def _candidate_registered(self, data: dict) -> None:
        experiment_id = data["experiment_id"]
        if experiment_id not in self.experiments:
            raise MemoryStateError(f"candidate references unknown experiment: {experiment_id}")
        candidate = _candidate(data["candidate"])
        self._check_campaign(candidate.campaign_id, "candidate")
        existing = self.candidates.get(candidate.id)
        if existing is not None:
            if (existing.sequence != candidate.sequence or
                    existing.structure_sha256 != candidate.structure_sha256 or
                    existing.structure_file != candidate.structure_file or
                    existing.parent_ids != candidate.parent_ids):
                raise MemoryStateError(f"candidate id reused with different content: {candidate.id}")
        else:
            missing = set(candidate.parent_ids) - set(self.candidates)
            if missing:
                raise MemoryStateError(f"candidate references unknown parents: {sorted(missing)}")
            self.candidates[candidate.id] = candidate
        self.candidate_experiments.setdefault(candidate.id, set()).add(experiment_id)

    def _evaluation_requested(self, data: dict) -> None:
        evaluation = _evaluation(data["evaluation"])
        self._check_campaign(evaluation.campaign_id, "evaluation")
        if evaluation.id in self.evaluations:
            raise MemoryStateError(f"duplicate evaluation: {evaluation.id}")
        if evaluation.experiment_id not in self.experiments:
            raise MemoryStateError(f"evaluation references unknown experiment: {evaluation.experiment_id}")
        if evaluation.candidate_id not in self.candidates:
            raise MemoryStateError(f"evaluation references unknown candidate: {evaluation.candidate_id}")
        if evaluation.experiment_id not in self.candidate_experiments[evaluation.candidate_id]:
            raise MemoryStateError("evaluation candidate is not registered in its experiment")
        self.evaluations[evaluation.id] = evaluation

    def _evaluation_completed(self, data: dict) -> None:
        evaluation_id = data["evaluation_id"]
        evaluation = self.evaluations.get(evaluation_id)
        if evaluation is None:
            raise MemoryStateError(f"completion references unknown evaluation: {evaluation_id}")
        status = data["status"]
        if status not in (EVALUATION_COMPLETED, EVALUATION_FAILED):
            raise MemoryStateError(f"invalid evaluation completion status: {status}")
        if evaluation.status != EVALUATION_REQUESTED:
            # Concurrent evaluators can race to close the same request. Keep the
            # first terminal result, but let a later completed measurement replace
            # an earlier failed attempt.
            if not (evaluation.status == EVALUATION_FAILED and status == EVALUATION_COMPLETED):
                return
        self.evaluations[evaluation_id] = replace(
            evaluation, status=status, completed_at=data["completed_at"],
            verdict=data.get("verdict"), failed_rules=tuple(data.get("failed_rules") or ()),
            checks=dict(data.get("checks") or {}), artifacts=dict(data.get("artifacts") or {}))

    def _observation_recorded(self, data: dict) -> None:
        observation = _observation(data["observation"])
        self._check_campaign(observation.campaign_id, "observation")
        if observation.id in self.observations:
            raise MemoryStateError(f"duplicate observation: {observation.id}")
        if observation.experiment_id not in self.experiments:
            raise MemoryStateError(f"observation references unknown experiment: {observation.experiment_id}")
        self.observations[observation.id] = observation

    def _experiment_completed(self, data: dict) -> None:
        experiment_id = data["experiment_id"]
        experiment = self.experiments.get(experiment_id)
        if experiment is None:
            raise MemoryStateError(f"completion references unknown experiment: {experiment_id}")
        if experiment.status != EXPERIMENT_RUNNING:
            raise MemoryStateError(f"experiment is already closed: {experiment_id}")
        status = data["status"]
        if status not in (EXPERIMENT_COMPLETED, EXPERIMENT_ABANDONED):
            raise MemoryStateError(f"invalid experiment completion status: {status}")
        self.experiments[experiment_id] = replace(
            experiment, status=status, closed_at=data["closed_at"],
            conclusion=data.get("conclusion"))

    def _tool_started(self, data: dict) -> None:
        tool_run = _tool_run(data["tool_run"])
        self._check_campaign(tool_run.campaign_id, "tool run")
        if tool_run.id in self.tool_runs:
            raise MemoryStateError(f"duplicate tool run: {tool_run.id}")
        if tool_run.experiment_id is not None and tool_run.experiment_id not in self.experiments:
            raise MemoryStateError(
                f"tool run references unknown experiment: {tool_run.experiment_id}")
        self.tool_runs[tool_run.id] = tool_run

    def _tool_completed(self, data: dict) -> None:
        tool_run_id = data["tool_run_id"]
        tool_run = self.tool_runs.get(tool_run_id)
        if tool_run is None:
            raise MemoryStateError(f"completion references unknown tool run: {tool_run_id}")
        status = data["status"]
        if status not in (TOOL_COMPLETED, TOOL_FAILED):
            raise MemoryStateError(f"invalid tool completion status: {status}")
        if tool_run.status != TOOL_RUNNING:
            if not (tool_run.status == TOOL_FAILED and status == TOOL_COMPLETED):
                return
        self.tool_runs[tool_run_id] = replace(
            tool_run, status=status, completed_at=data["completed_at"],
            outputs=dict(data.get("outputs") or {}),
            artifacts=tuple(data.get("artifacts") or ()), error=data.get("error"))

    def experiments_for(self, status: str | None = None) -> list[Experiment]:
        values = self.experiments.values()
        if status is not None:
            values = [value for value in values if value.status == status]
        return sorted(values, key=lambda value: (value.created_at, value.id))

    def candidates_for(self, experiment_id: str | None = None) -> list[Candidate]:
        if experiment_id is None:
            values = self.candidates.values()
        else:
            values = [self.candidates[cid] for cid, ids in self.candidate_experiments.items()
                      if experiment_id in ids]
        return sorted(values, key=lambda value: (value.created_at, value.id))

    def evaluations_for(self, *, experiment_id: str | None = None,
                        candidate_id: str | None = None,
                        status: str | None = None) -> list[Evaluation]:
        values = self.evaluations.values()
        if experiment_id is not None:
            values = [value for value in values if value.experiment_id == experiment_id]
        if candidate_id is not None:
            values = [value for value in values if value.candidate_id == candidate_id]
        if status is not None:
            values = [value for value in values if value.status == status]
        return sorted(values, key=lambda value: (value.requested_at, value.id))

    def observations_for(self, experiment_id: str) -> list[Observation]:
        values = [value for value in self.observations.values()
                  if value.experiment_id == experiment_id]
        return sorted(values, key=lambda value: (value.created_at, value.id))

    def tool_runs_for(self, *, experiment_id: str | None = None,
                      status: str | None = None) -> list[ToolRun]:
        values = self.tool_runs.values()
        if experiment_id is not None:
            values = [value for value in values if value.experiment_id == experiment_id]
        if status is not None:
            values = [value for value in values if value.status == status]
        return sorted(values, key=lambda value: (value.created_at, value.id))

    def summary(self) -> dict[str, Any]:
        statuses: dict[str, int] = {name: 0 for name in EXPERIMENT_STATUSES}
        for experiment in self.experiments.values():
            statuses[experiment.status] += 1
        evaluation_statuses = {name: 0 for name in (
            EVALUATION_REQUESTED, EVALUATION_COMPLETED, EVALUATION_FAILED)}
        for evaluation in self.evaluations.values():
            evaluation_statuses[evaluation.status] += 1
        tool_statuses = {name: 0 for name in (TOOL_RUNNING, TOOL_COMPLETED, TOOL_FAILED)}
        for tool_run in self.tool_runs.values():
            tool_statuses[tool_run.status] += 1
        return {
            "campaign": asdict(self.campaign),
            "events": self.events,
            "experiments": len(self.experiments),
            "experiment_status": statuses,
            "candidates": len(self.candidates),
            "evaluations": len(self.evaluations),
            "evaluation_status": evaluation_statuses,
            "observations": len(self.observations),
            "tool_runs": len(self.tool_runs),
            "tool_run_status": tool_statuses,
        }

    def experiment_detail(self, experiment_id: str) -> dict[str, Any]:
        """Return the evidence view an agent needs to resume one experiment."""
        experiment = self.experiments.get(experiment_id)
        if experiment is None:
            raise MemoryStateError(f"unknown experiment: {experiment_id}")
        candidates = []
        for candidate in self.candidates_for(experiment_id):
            candidates.append({
                "candidate": asdict(candidate),
                "evaluations": [asdict(item) for item in self.evaluations_for(
                    experiment_id=experiment_id, candidate_id=candidate.id)],
            })
        return {
            "experiment": asdict(experiment),
            "candidates": candidates,
            "observations": [asdict(item) for item in self.observations_for(experiment_id)],
            "tool_runs": [asdict(item) for item in self.tool_runs_for(
                experiment_id=experiment_id)],
        }

    def _check_campaign(self, campaign_id: str, kind: str) -> None:
        if campaign_id != self.campaign.id:
            raise MemoryStateError(f"{kind} belongs to a different campaign: {campaign_id}")


def _experiment(data: dict) -> Experiment:
    return Experiment(**{**data, "tags": tuple(data.get("tags") or ())})


def _candidate(data: dict) -> Candidate:
    return Candidate(**{**data, "parent_ids": tuple(data.get("parent_ids") or ()),
                        "origin": dict(data.get("origin") or {}),
                        "metadata": dict(data.get("metadata") or {})})


def _evaluation(data: dict) -> Evaluation:
    return Evaluation(**{**data, "failed_rules": tuple(data.get("failed_rules") or ()),
                         "checks": dict(data.get("checks") or {}),
                         "artifacts": dict(data.get("artifacts") or {})})


def _observation(data: dict) -> Observation:
    return Observation(**{**data, "evidence": tuple(data.get("evidence") or ())})


def _tool_run(data: dict) -> ToolRun:
    return ToolRun(**{**data, "request": dict(data.get("request") or {}),
                      "outputs": dict(data.get("outputs") or {}),
                      "artifacts": tuple(data.get("artifacts") or ())})
