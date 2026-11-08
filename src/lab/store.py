"""One append-only transaction log, serialized across threads and processes.

All writes validate a complete proposed state before fsync. There is no writable
secondary index, compatibility projector, or separate source of scientific truth.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
import fcntl
import json
import hashlib
import os
import threading
from copy import deepcopy
from pathlib import Path
from typing import Callable

from kernel.utils import digest, now
from .domain import (SCHEMA_VERSION, TERMINAL_STATES, Candidate, CandidateSet, Evaluation,
                     EvaluationUse, Experiment, Job, Measurement, Note, Prediction, Structure, decode)


class StoreError(ValueError):
    pass


class Store:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.path = self.root / "journal.jsonl"
        self.lock_path = self.root / ".journal.lock"
        self._mutex = threading.RLock()
        self._cache = None

    @contextmanager
    def _locked(self, exclusive):
        with self._mutex, self.lock_path.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH)
            try:
                yield
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)

    def _read(self):
        state, previous, seq, offset = {}, None, 0, 0
        content_hash = hashlib.sha256()
        with self.path.open(encoding="utf-8") as stream:
            stat = os.fstat(stream.fileno())
            signature = (stat.st_ino, stat.st_size, stat.st_mtime_ns)
            if self._cache:
                old_signature, state, previous, seq, offset, prefix_hash = self._cache
                if signature == old_signature:
                    return state, previous, seq
                # The only write operation is append under this same lock.
                # Truncation/replacement/in-place edits require a complete replay.
                if signature[0] != old_signature[0] or signature[1] <= old_signature[1]:
                    state, previous, seq, offset = {}, None, 0, 0
                else:
                    # Detect prefix edits even if an uncooperative writer appends
                    # at the same time. Hashing bytes is much cheaper than replay.
                    with self.path.open("rb") as raw:
                        remaining = offset
                        while remaining:
                            chunk = raw.read(min(remaining, 1 << 20))
                            if not chunk:
                                break
                            content_hash.update(chunk)
                            remaining -= len(chunk)
                    if remaining or content_hash.hexdigest() != prefix_hash:
                        state, previous, seq, offset = {}, None, 0, 0
                        content_hash = hashlib.sha256()
            stream.seek(offset)
            for number, line in enumerate(stream, seq + 1):
                content_hash.update(line.encode("utf-8"))
                try:
                    event = json.loads(line)
                    if event["schema_version"] != SCHEMA_VERSION:
                        raise StoreError("Unsupported journal schema; explicitly import historical inputs")
                    checksum = event.pop("sha256")
                    if checksum != digest(event) or event["previous"] != previous or event["seq"] != number:
                        raise StoreError("Transaction chain does not match")
                    changes = [decode(item) for item in event["records"]]
                    state = self._apply(state, changes)
                    previous, seq = checksum, number
                except (ValueError, TypeError, KeyError) as exc:
                    raise StoreError(f"Journal line {number}: {exc}") from exc
            self._cache = signature, state, previous, seq, stream.tell(), content_hash.hexdigest()
        return state, previous, seq

    def read(self):
        with self._locked(False):
            return deepcopy(self._read()[0])

    def boundary(self):
        with self._locked(False):
            _, checksum, sequence = self._read()
            return {"sequence": sequence, "sha256": checksum}

    def read_at(self, boundary):
        """Verify and read an immutable history prefix, excluding later rounds."""
        sequence, checksum = boundary['sequence'], boundary['sha256']
        if type(sequence) is not int or sequence < 0:
            raise StoreError('Invalid history boundary')
        state, previous, count = {}, None, 0
        with self._locked(False), self.path.open() as stream:
            for line in stream:
                if count == sequence:
                    break
                event = json.loads(line)
                observed = event.pop('sha256')
                if (event['schema_version'] != SCHEMA_VERSION or event['seq'] != count + 1
                        or event['previous'] != previous or digest(event) != observed):
                    raise StoreError('History transaction chain does not match')
                state = self._apply(state, [decode(item) for item in event['records']])
                count, previous = count + 1, observed
        if count != sequence or previous != checksum:
            raise StoreError('History boundary does not match its journal')
        return state

    def transaction(self, prepare: Callable):
        """prepare(state) returns (records to insert/update, caller result)."""
        with self._locked(True):
            state, previous, seq = self._read()
            records, result = prepare(deepcopy(state))
            if not records:
                return result
            self._apply(state, records)
            event = {"schema_version": SCHEMA_VERSION, "seq": seq + 1,
                     "previous": previous, "at": now(),
                     "records": [record.to_dict() for record in records]}
            event["sha256"] = digest(event)
            encoded = json.dumps(event, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n"
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            return result

    def put(self, *records):
        return self.transaction(lambda state: (list(records), list(records)))

    @staticmethod
    def _apply(state, records):
        result = dict(state)
        seen = set()
        for record in records:
            # Round-trip validation rejects unrecognized data before it hits disk.
            record = decode(record.to_dict())
            if record.id in seen:
                raise StoreError(f"Duplicate ID in transaction: {record.id}")
            seen.add(record.id)
            old = result.get(record.id)
            if old is not None:
                if type(old) is not type(record):
                    raise StoreError("An object ID cannot change kind")
                if isinstance(record, Experiment):
                    if old.status != "running" or record.status not in {"completed", "abandoned"}:
                        raise StoreError("Experiment can only transition from running to a terminal state")
                    if replace(old, status=record.status, conclusion=record.conclusion,
                               closed_at=record.closed_at) != record:
                        raise StoreError("Experiment identity and hypothesis are immutable")
                elif isinstance(record, Job):
                    if record.revision != old.revision + 1:
                        raise StoreError("Job revision is stale")
                    if (record.request != old.request or record.request_sha256 != old.request_sha256 or
                            record.idempotency_key != old.idempotency_key or record.created_at != old.created_at):
                        raise StoreError("Job request is immutable")
                    if old.execution in TERMINAL_STATES:
                        raise StoreError("Terminal jobs are immutable; create a new attempt")
                    if old.execution == "running" and record.execution == "queued":
                        raise StoreError("A running job cannot silently requeue")
                else:
                    raise StoreError(f"Scientific records are immutable: {record.id}")
            result[record.id] = record
        for record in records:
            Store._references(record, result)
        return result

    @staticmethod
    def _references(record, state):
        def require(object_id, cls):
            obj = state.get(object_id)
            if not isinstance(obj, cls):
                raise StoreError(f"Missing {cls.kind}: {object_id}")
            return obj
        if isinstance(record, Structure):
            candidate = require(record.candidate_id, Candidate)
            if record.chains.get("B") != candidate.sequence:
                raise StoreError("Structure binder sequence differs from candidate")
            if record.parent_id is not None:
                require(record.parent_id, Structure)
        if isinstance(record, CandidateSet):
            require(record.experiment_id, Experiment)
            for item in record.items:
                require(item["candidate_id"], Candidate)
                if item.get("structure_id"):
                    structure = require(item["structure_id"], Structure)
                    if structure.candidate_id != item["candidate_id"]:
                        raise StoreError("Set structure belongs to another candidate")
                for parent_id in item.get("parent_ids", []):
                    require(parent_id, Candidate)
        if isinstance(record, (Prediction, Measurement, Evaluation)):
            require(record.candidate_id, Candidate)
            structure = require(record.structure_id, Structure)
            if structure.candidate_id != record.candidate_id:
                raise StoreError("Scientific result structure belongs to another candidate")
        if isinstance(record, Prediction):
            if structure.role != "prediction":
                raise StoreError("Prediction output needs prediction structure role")
            if record.input_structure_id is not None:
                require(record.input_structure_id, Structure)
        if isinstance(record, Evaluation):
            require(record.experiment_id, Experiment)
            if structure.role == "prediction":
                raise StoreError("Prediction coordinates cannot substitute for a submitted design")
        if isinstance(record, EvaluationUse):
            for item in record.items:
                require(item['evaluation_id'], Evaluation)
        if isinstance(record, Note):
            require(record.experiment_id, Experiment)
            for evidence_id in record.evidence_ids:
                if evidence_id not in state:
                    raise StoreError(f"Unknown evidence reference: {evidence_id}")
