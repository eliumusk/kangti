"""Agent-facing facade over the lab journal.

This is intentionally not a policy engine. It records experiments, candidates,
evaluations and observations; the agent decides why and when to create them.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict
import threading
import uuid

from utils import digest, now

from .domain import (
    AMINO_ACIDS,
    EVALUATION_COMPLETED,
    EVALUATION_FAILED,
    EVALUATION_REQUESTED,
    EXPERIMENT_ABANDONED,
    EXPERIMENT_COMPLETED,
    EXPERIMENT_RUNNING,
    TOOL_COMPLETED,
    TOOL_FAILED,
    TOOL_RUNNING,
    Campaign,
    Candidate,
    Evaluation,
    Experiment,
    Observation,
    ToolRun,
)
from .journal import Journal
from .memory import CampaignMemory
from .workspace import Workspace


class Lab:
    def __init__(self, workspace: Workspace, journal: Journal, memory: CampaignMemory):
        self.workspace = workspace
        self.journal = journal
        self.memory = memory
        self._write_lock = threading.RLock()

    @classmethod
    def initialize(cls, root, target: str, site: str, *, metadata=None,
                   context=None, kind="experiment") -> "Lab":
        if not isinstance(target, str) or not target.strip():
            raise ValueError("target must be a non-empty string")
        if not isinstance(site, str) or not site.strip():
            raise ValueError("site must be a non-empty string")
        campaign = Campaign(
            id=f"campaign-{uuid.uuid4().hex[:12]}",
            target=target.strip(),
            site=site.strip(),
            created_at=now(),
            metadata=dict(metadata or {}),
            kind=kind,
        )
        workspace = Workspace.initialize(root, campaign, context)
        return cls(workspace, workspace.journal(), CampaignMemory(campaign))

    @classmethod
    def open(cls, root) -> "Lab":
        workspace = Workspace.open(root)
        return cls(workspace, workspace.journal(), CampaignMemory.load(workspace))

    @property
    def campaign(self) -> Campaign:
        return self.memory.campaign

    def start_experiment(self, hypothesis: str, *, tags=()) -> Experiment:
        hypothesis = _text(hypothesis, "hypothesis")
        experiment = Experiment(
            id=f"exp-{uuid.uuid4().hex[:12]}",
            campaign_id=self.campaign.id,
            hypothesis=hypothesis,
            created_at=now(),
            tags=tuple(_strings(tags, "tag")),
        )
        self._append("experiment_started", {"experiment": asdict(experiment)})
        return experiment

    def register_candidates(self, experiment_id: str, items) -> list[Candidate]:
        self._running_experiment(experiment_id)
        items = list(items)
        if not items:
            raise ValueError("at least one candidate is required")
        registered_at = now()
        prepared: list[Candidate] = []
        batch_ids: set[str] = set()
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("each candidate must be an object")
            sequence = _sequence(item.get("sequence"))
            structure_file = _text(item.get("structure_file"), "structure_file")
            source = self.workspace.path(structure_file)
            if not source.is_file():
                raise ValueError(f"candidate structure does not exist: {structure_file}")
            if source.stat().st_size == 0:
                raise ValueError(f"candidate structure is empty: {structure_file}")
            parent_ids = tuple(dict.fromkeys(_strings(item.get("parent_ids"), "parent_id")))
            for parent_id in parent_ids:
                if parent_id not in self.memory.candidates and parent_id not in batch_ids:
                    raise ValueError(f"candidate references unknown parent: {parent_id}")
            structure_sha256, frozen_file = self.workspace.freeze_structure(source)
            candidate = Candidate(
                id=_candidate_id(sequence, structure_sha256),
                campaign_id=self.campaign.id,
                sequence=sequence,
                structure_file=frozen_file,
                structure_sha256=structure_sha256,
                created_at=registered_at,
                parent_ids=parent_ids,
                origin=_mapping(item.get("origin"), "origin"),
                metadata=_mapping(item.get("metadata"), "metadata"),
                source_structure_file=source.relative_to(self.workspace.root).as_posix(),
            )
            existing = self.memory.candidates.get(candidate.id)
            if existing is not None and not _same_candidate(candidate, [existing]):
                raise ValueError(f"candidate content already exists with different lineage: "
                                 f"{candidate.id}")
            if candidate.id in batch_ids and not _same_candidate(candidate, prepared):
                raise ValueError(f"batch contains conflicting candidate: {candidate.id}")
            batch_ids.add(candidate.id)
            prepared.append(candidate)

        result = []
        for candidate in _unique(prepared):
            if experiment_id not in self.memory.candidate_experiments.get(candidate.id, set()):
                self._append("candidate_registered", {
                    "experiment_id": experiment_id,
                    "candidate": asdict(candidate),
                })
            result.append(self.memory.candidates[candidate.id])
        return result

    def request_evaluations(self, experiment_id: str, candidate_ids, *,
                            protocol: str | None = None,
                            reuse: bool = False) -> list[Evaluation]:
        self._running_experiment(experiment_id)
        candidate_ids = list(dict.fromkeys(candidate_ids))
        if not candidate_ids:
            raise ValueError("at least one candidate is required")
        for candidate_id in candidate_ids:
            if candidate_id not in self.memory.candidates:
                raise ValueError(f"unknown candidate: {candidate_id}")
            if experiment_id not in self.memory.candidate_experiments[candidate_id]:
                raise ValueError(f"candidate is not registered in experiment: {candidate_id}")
        normalized_protocol = _text(protocol, "protocol") if protocol is not None else None
        existing = {}
        if reuse:
            for evaluation in self.memory.evaluations_for(experiment_id=experiment_id):
                if (evaluation.candidate_id not in candidate_ids or
                        evaluation.protocol != normalized_protocol):
                    continue
                if evaluation.status == EVALUATION_COMPLETED:
                    existing[evaluation.candidate_id] = evaluation
                elif (evaluation.status == EVALUATION_REQUESTED and
                      evaluation.candidate_id not in existing):
                    existing[evaluation.candidate_id] = evaluation

        result = []
        for candidate_id in candidate_ids:
            evaluation = existing.get(candidate_id)
            if evaluation is None:
                evaluation = Evaluation(
                    id=f"eval-{uuid.uuid4().hex[:12]}",
                    campaign_id=self.campaign.id,
                    experiment_id=experiment_id,
                    candidate_id=candidate_id,
                    requested_at=now(),
                    protocol=normalized_protocol,
                )
                self._append("evaluation_requested", {"evaluation": asdict(evaluation)})
            result.append(evaluation)
        return result

    def complete_evaluation(self, evaluation_id: str, *, status: str,
                            verdict: str | None = None, failed_rules=(),
                            checks=None, artifacts=None) -> Evaluation:
        if status not in (EVALUATION_COMPLETED, EVALUATION_FAILED):
            raise ValueError(f"invalid evaluation status: {status}")
        evaluation = self.memory.evaluations.get(evaluation_id)
        if evaluation is None:
            raise ValueError(f"unknown evaluation: {evaluation_id}")
        if evaluation.status != EVALUATION_REQUESTED:
            raise ValueError(f"evaluation is already closed: {evaluation_id}")
        self._append("evaluation_completed", {
            "evaluation_id": evaluation_id,
            "status": status,
            "completed_at": now(),
            "verdict": verdict,
            "failed_rules": _strings(failed_rules, "failed_rules"),
            "checks": _mapping(checks, "checks"),
            "artifacts": _mapping(artifacts, "artifacts"),
        })
        return self.memory.evaluations[evaluation_id]

    def record_observation(self, experiment_id: str, text: str, *, evidence=()) -> Observation:
        self._experiment(experiment_id)
        observation = Observation(
            id=f"obs-{uuid.uuid4().hex[:12]}",
            campaign_id=self.campaign.id,
            experiment_id=experiment_id,
            text=_text(text, "text"),
            created_at=now(),
            evidence=tuple(_strings(evidence, "evidence")),
        )
        self._append("observation_recorded", {"observation": asdict(observation)})
        return observation

    def start_tool_run(self, tool: str, action: str, request=None, *,
                       experiment_id: str | None = None) -> ToolRun:
        if experiment_id is not None:
            self._experiment(experiment_id)
        tool_run = ToolRun(
            id=f"toolrun-{uuid.uuid4().hex[:12]}",
            campaign_id=self.campaign.id,
            tool=_text(tool, "tool"),
            action=_text(action, "action"),
            created_at=now(),
            experiment_id=experiment_id,
            request=_mapping(request, "request"),
        )
        self._append("tool_started", {"tool_run": asdict(tool_run)})
        return tool_run

    def complete_tool_run(self, tool_run_id: str, *, status: str,
                          outputs=None, artifacts=(), error: str | None = None) -> ToolRun:
        if status not in (TOOL_COMPLETED, TOOL_FAILED):
            raise ValueError(f"invalid tool run status: {status}")
        tool_run = self.memory.tool_runs.get(tool_run_id)
        if tool_run is None:
            raise ValueError(f"unknown tool run: {tool_run_id}")
        if tool_run.status != TOOL_RUNNING:
            raise ValueError(f"tool run is already closed: {tool_run_id}")
        artifact_paths = _strings(artifacts, "artifacts")
        for relative in artifact_paths:
            if not self.workspace.path(relative).exists():
                raise ValueError(f"tool artifact does not exist: {relative}")
        self._append("tool_completed", {
            "tool_run_id": tool_run_id,
            "status": status,
            "completed_at": now(),
            "outputs": _mapping(outputs, "outputs"),
            "artifacts": artifact_paths,
            "error": _text(error, "error") if error is not None else None,
        })
        return self.memory.tool_runs[tool_run_id]

    def close_experiment(self, experiment_id: str, conclusion: str, *,
                         abandoned: bool = False) -> Experiment:
        self._running_experiment(experiment_id)
        status = EXPERIMENT_ABANDONED if abandoned else EXPERIMENT_COMPLETED
        self._append("experiment_completed", {
            "experiment_id": experiment_id,
            "status": status,
            "closed_at": now(),
            "conclusion": _text(conclusion, "conclusion"),
        })
        return self.memory.experiments[experiment_id]

    def status(self) -> dict:
        return self.memory.summary()

    def _experiment(self, experiment_id: str) -> Experiment:
        experiment = self.memory.experiments.get(experiment_id)
        if experiment is None:
            raise ValueError(f"unknown experiment: {experiment_id}")
        return experiment

    def _running_experiment(self, experiment_id: str) -> Experiment:
        experiment = self._experiment(experiment_id)
        if experiment.status != EXPERIMENT_RUNNING:
            raise ValueError(f"experiment is not running: {experiment_id}")
        return experiment

    def _append(self, event_type: str, data: dict) -> dict:
        with self._write_lock:
            event = self.journal.append(event_type, data)
            self.memory.apply(event)
            return event


def _candidate_id(sequence: str, structure_sha256: str) -> str:
    value = digest({"sequence": sequence, "structure_sha256": structure_sha256})
    return f"cand-{value[:16]}"


def _sequence(value) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("sequence must be a non-empty string")
    sequence = value.strip().upper()
    if set(sequence) - set(AMINO_ACIDS):
        raise ValueError("sequence contains non-amino-acid characters")
    return sequence


def _text(value, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value.strip()


def _strings(values, name: str) -> list[str]:
    if values is None:
        return []
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{name} must be a sequence of strings")
    return [_text(value, name) for value in values]


def _mapping(value, name: str) -> dict:
    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise ValueError(f"{name} must be an object")
    return dict(value)


def _unique(candidates: list[Candidate]) -> list[Candidate]:
    seen, result = set(), []
    for candidate in candidates:
        if candidate.id not in seen:
            seen.add(candidate.id)
            result.append(candidate)
    return result


def _same_candidate(candidate: Candidate, prepared: list[Candidate]) -> bool:
    for existing in prepared:
        if existing.id != candidate.id:
            continue
        return (existing.sequence == candidate.sequence and
                existing.structure_sha256 == candidate.structure_sha256 and
                existing.structure_file == candidate.structure_file and
                existing.parent_ids == candidate.parent_ids)
    return False
