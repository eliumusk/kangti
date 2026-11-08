"""Schema 2 scientific records. Coordinates, predictions and verdicts are distinct."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from typing import Any, ClassVar
import uuid


def new_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:16]}"

SCHEMA_VERSION = 2
AMINO_ACIDS = frozenset("ACDEFGHIKLMNPQRSTVWY")
EXECUTION_STATES = frozenset({"queued", "running", "succeeded", "failed", "cancelled", "timed_out", "interrupted"})
TERMINAL_STATES = EXECUTION_STATES - {"queued", "running"}
PRODUCTION_STATES = frozenset({"not_applicable", "produced", "empty", "partial"})


@dataclass(frozen=True, kw_only=True)
class Record:
    kind: ClassVar[str]
    id: str
    created_at: str

    def to_dict(self) -> dict:
        return {"kind": self.kind, **asdict(self)}


@dataclass(frozen=True, kw_only=True)
class Campaign:
    id: str
    target: str
    site: str
    created_at: str
    contract_sha256: str
    kind: str = "experiment"
    schema_version: int = SCHEMA_VERSION

    def __post_init__(self):
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError("Unsupported campaign schema; import selected inputs into a new campaign")
        if self.kind not in {"experiment", "test"}:
            raise ValueError("Campaign kind must be experiment or test")


@dataclass(frozen=True, kw_only=True)
class Experiment(Record):
    kind: ClassVar[str] = "experiment"
    hypothesis: str
    status: str = "running"
    conclusion: str | None = None
    closed_at: str | None = None


@dataclass(frozen=True, kw_only=True)
class Candidate(Record):
    kind: ClassVar[str] = "candidate"
    sequence: str
    sequence_sha256: str

    def __post_init__(self):
        if not self.sequence or set(self.sequence) - AMINO_ACIDS:
            raise ValueError("Candidate needs a nonempty canonical amino-acid sequence")


@dataclass(frozen=True, kw_only=True)
class Structure(Record):
    kind: ClassVar[str] = "structure"
    candidate_id: str
    path: str
    sha256: str
    role: str
    chains: dict[str, str]
    source: dict[str, Any]
    parent_id: str | None = None

    def __post_init__(self):
        if self.role not in {"design", "reference", "prediction"}:
            raise ValueError("Structure role must be design, reference or prediction")


@dataclass(frozen=True, kw_only=True)
class CandidateSet(Record):
    kind: ClassVar[str] = "candidate_set"
    experiment_id: str
    method: str
    items: list[dict[str, Any]]
    parameters: dict[str, Any] = field(default_factory=dict)
    rejected: list[dict[str, Any]] = field(default_factory=list)
    source: dict[str, Any] = field(default_factory=dict)
    job_id: str | None = None


@dataclass(frozen=True, kw_only=True)
class Prediction(Record):
    kind: ClassVar[str] = "prediction"
    candidate_id: str
    structure_id: str
    model: str
    protocol: dict[str, Any]
    metrics: dict[str, Any]
    source: dict[str, Any]
    input_structure_id: str | None = None
    job_id: str | None = None


@dataclass(frozen=True, kw_only=True)
class Measurement(Record):
    kind: ClassVar[str] = "measurement"
    candidate_id: str
    structure_id: str
    method: str
    values: dict[str, Any]
    definitions: dict[str, str]
    source: dict[str, Any]
    job_id: str | None = None


@dataclass(frozen=True, kw_only=True)
class Evaluation(Record):
    kind: ClassVar[str] = "evaluation"
    candidate_id: str
    structure_id: str
    experiment_id: str
    contract_sha256: str
    verdict: str
    checks: dict[str, Any]
    failed_rules: list[str]
    source: dict[str, Any]
    job_id: str | None = None

    def __post_init__(self):
        if self.verdict not in {"pass", "fail", "incomplete"}:
            raise ValueError("V4 verdict must be pass, fail or incomplete")


@dataclass(frozen=True, kw_only=True)
class EvaluationUse(Record):
    """A request's reuse attribution, separate from immutable scientific verdicts."""
    kind: ClassVar[str] = "evaluation_use"
    items: list[dict[str, Any]]
    job_id: str | None = None
    experiment_id: str | None = None


@dataclass(frozen=True, kw_only=True)
class Evidence(Record):
    kind: ClassVar[str] = "evidence"
    title: str
    source: dict[str, Any]
    text: str = ""


@dataclass(frozen=True, kw_only=True)
class Note(Record):
    kind: ClassVar[str] = "note"
    experiment_id: str
    text: str
    evidence_ids: list[str] = field(default_factory=list)


@dataclass(frozen=True, kw_only=True)
class Job(Record):
    kind: ClassVar[str] = "job"
    request: dict[str, Any]
    request_sha256: str
    idempotency_key: str
    execution: str = "queued"
    production: str = "not_applicable"
    phase: str = "queued"
    result: dict[str, Any] = field(default_factory=dict)
    error: dict[str, Any] | None = None
    started_at: str | None = None
    finished_at: str | None = None
    heartbeat_at: str | None = None
    pid: int | None = None
    process_identity: str | None = None
    host: str | None = None
    cancellation_requested: bool = False
    revision: int = 0

    def __post_init__(self):
        if self.execution not in EXECUTION_STATES or self.production not in PRODUCTION_STATES:
            raise ValueError("Invalid execution or production state")


RECORD_TYPES = {t.kind: t for t in (Experiment, Candidate, Structure, CandidateSet,
                                   Prediction, Measurement, Evaluation, EvaluationUse, Evidence, Note, Job)}


def decode(value: dict) -> Record:
    if not isinstance(value, dict) or value.get("kind") not in RECORD_TYPES:
        raise ValueError("Unknown record kind")
    cls = RECORD_TYPES[value["kind"]]
    if set(value) - {"kind", *(f.name for f in fields(cls))}:
        raise ValueError(f"Unexpected fields in {cls.kind}")
    obj = cls(**{k: v for k, v in value.items() if k != "kind"})
    if not isinstance(obj.id, str) or not obj.id or not obj.created_at:
        raise ValueError("Record identity and timestamp are required")
    return obj
