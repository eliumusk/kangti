"""Pure domain objects for the agent-native lab.

No disk access, no subprocesses, no strategy. These records are the stable vocabulary
shared by the journal, memory, tools and evaluator.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

SCHEMA_VERSION = 1

CAMPAIGN_EXPERIMENT = "experiment"
CAMPAIGN_TEST = "test"
CAMPAIGN_KINDS = frozenset({CAMPAIGN_EXPERIMENT, CAMPAIGN_TEST})

EXPERIMENT_RUNNING = "running"
EXPERIMENT_COMPLETED = "completed"
EXPERIMENT_ABANDONED = "abandoned"
EXPERIMENT_STATUSES = frozenset({EXPERIMENT_RUNNING, EXPERIMENT_COMPLETED, EXPERIMENT_ABANDONED})

EVALUATION_REQUESTED = "requested"
EVALUATION_COMPLETED = "completed"
EVALUATION_FAILED = "failed"
EVALUATION_STATUSES = frozenset({EVALUATION_REQUESTED, EVALUATION_COMPLETED, EVALUATION_FAILED})

TOOL_RUNNING = "running"
TOOL_COMPLETED = "completed"
TOOL_FAILED = "failed"
TOOL_STATUSES = frozenset({TOOL_RUNNING, TOOL_COMPLETED, TOOL_FAILED})

AMINO_ACIDS = frozenset("ACDEFGHIKLMNPQRSTVWY")


@dataclass(frozen=True)
class Campaign:
    id: str
    target: str
    site: str
    created_at: str
    schema_version: int = SCHEMA_VERSION
    metadata: dict[str, Any] = field(default_factory=dict)
    kind: str = CAMPAIGN_EXPERIMENT

    def __post_init__(self):
        if self.kind not in CAMPAIGN_KINDS:
            raise ValueError(f"Unsupported campaign kind: {self.kind!r}")


@dataclass(frozen=True)
class Experiment:
    id: str
    campaign_id: str
    hypothesis: str
    created_at: str
    status: str = EXPERIMENT_RUNNING
    closed_at: str | None = None
    conclusion: str | None = None
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class Candidate:
    """A sequence plus a concrete structure, identified by their content.

    The same content can be registered in more than one experiment; that relationship
    lives in memory, not in the candidate record.
    """

    id: str
    campaign_id: str
    sequence: str
    structure_file: str
    structure_sha256: str
    created_at: str
    parent_ids: tuple[str, ...] = ()
    origin: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    source_structure_file: str | None = None


@dataclass(frozen=True)
class Evaluation:
    id: str
    campaign_id: str
    experiment_id: str
    candidate_id: str
    requested_at: str
    protocol: str | None = None
    status: str = EVALUATION_REQUESTED
    completed_at: str | None = None
    verdict: str | None = None
    failed_rules: tuple[str, ...] = ()
    checks: dict[str, Any] = field(default_factory=dict)
    artifacts: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Observation:
    id: str
    campaign_id: str
    experiment_id: str
    text: str
    created_at: str
    evidence: tuple[str, ...] = ()


@dataclass(frozen=True)
class ToolRun:
    id: str
    campaign_id: str
    tool: str
    action: str
    created_at: str
    experiment_id: str | None = None
    status: str = TOOL_RUNNING
    completed_at: str | None = None
    request: dict[str, Any] = field(default_factory=dict)
    outputs: dict[str, Any] = field(default_factory=dict)
    artifacts: tuple[str, ...] = ()
    error: str | None = None
