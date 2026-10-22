"""Append-only JSONL journal.

The journal is the only source of truth for lab state. Writers append one validated
event per line and fsync it; readers fail loudly on corruption rather than silently
skipping a line that may have contained a verdict.
"""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
from typing import Any, Mapping
import uuid

from utils import now

from .domain import SCHEMA_VERSION


class JournalError(RuntimeError):
    """The journal is malformed or cannot be appended safely."""


class Journal:
    def __init__(self, path):
        self.path = Path(path)

    def append(self, event_type: str, data: Mapping[str, Any], *, at: str | None = None) -> dict:
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError("event_type must be a non-empty string")
        if not isinstance(data, Mapping):
            raise ValueError("event data must be a mapping")
        event = {
            "schema_version": SCHEMA_VERSION,
            "event_id": f"evt-{uuid.uuid4().hex[:12]}",
            "type": event_type,
            "at": at or now(),
            "data": dict(data),
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(event, ensure_ascii=False, sort_keys=True, allow_nan=False)
        with self.path.open("a", encoding="utf-8") as handle:
            with _file_lock(handle, exclusive=True):
                handle.write(line + "\n")
                handle.flush()
                os.fsync(handle.fileno())
        return event

    def read(self) -> list[dict]:
        if not self.path.is_file():
            return []
        events = []
        with self.path.open("r", encoding="utf-8") as handle:
            with _file_lock(handle, exclusive=False):
                for number, line in enumerate(handle, 1):
                    try:
                        event = json.loads(line)
                    except ValueError as exc:
                        raise JournalError(f"journal line {number} is not valid JSON") from exc
                    self._validate(event, number)
                    events.append(event)
        event_ids = [event["event_id"] for event in events]
        if len(event_ids) != len(set(event_ids)):
            raise JournalError("journal contains duplicate event_id values")
        return events

    @staticmethod
    def _validate(event: Any, line_number: int) -> None:
        if not isinstance(event, dict):
            raise JournalError(f"journal line {line_number} is not an object")
        required = {"schema_version", "event_id", "type", "at", "data"}
        if set(event) != required:
            raise JournalError(f"journal line {line_number} has invalid keys")
        if event["schema_version"] != SCHEMA_VERSION:
            raise JournalError(f"journal line {line_number} has unsupported schema version")
        if not isinstance(event["event_id"], str) or not event["event_id"]:
            raise JournalError(f"journal line {line_number} has invalid event_id")
        if not isinstance(event["type"], str) or not event["type"]:
            raise JournalError(f"journal line {line_number} has invalid type")
        if not isinstance(event["at"], str) or not event["at"]:
            raise JournalError(f"journal line {line_number} has invalid timestamp")
        if not isinstance(event["data"], dict):
            raise JournalError(f"journal line {line_number} has invalid data")


@contextmanager
def _file_lock(handle, *, exclusive: bool):
    """Serialize appends and prevent readers from observing a partial line."""
    operation = fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH
    fcntl.flock(handle.fileno(), operation)
    try:
        yield
    finally:
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
