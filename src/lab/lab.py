"""Scientific object service. No search policy and no compatibility state."""
from __future__ import annotations

from dataclasses import replace
import hashlib
from pathlib import Path
import uuid

from kernel.utils import digest, file_hash, now
from .domain import (Candidate, CandidateSet, Campaign, Evidence, Evaluation, Experiment,
                     Measurement, Note, Prediction, Structure)
from .store import Store
from .workspace import Workspace


def new_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:16]}"


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")
    return value.strip()


class Lab:
    def __init__(self, workspace):
        self.workspace = workspace
        self.campaign = workspace.campaign()
        self.store = Store(workspace.root)

    @classmethod
    def initialize(cls, root, target, site, *, kind="experiment"):
        from .contract import build
        root = Path(root).resolve()
        if root.exists() and any(root.iterdir()):
            raise ValueError("New campaign directory must be empty")
        root.mkdir(parents=True, exist_ok=True)
        context = build(target, site, root)
        campaign = Campaign(id=new_id("campaign"), target=target, site=site, kind=kind,
                            created_at=now(), contract_sha256=digest(context))
        lab = cls(Workspace.initialize(root, campaign, context))
        from biology.structures import pdb_sequences
        frozen, sha = lab.workspace.freeze(root / "inputs/seed-complex.pdb")
        chains = pdb_sequences(lab.workspace.path(frozen))
        sequence_sha = hashlib.sha256(chains["B"].encode()).hexdigest()
        candidate = Candidate(id=f"cand-{sequence_sha[:24]}", created_at=now(), sequence=chains["B"], sequence_sha256=sequence_sha)
        structure = Structure(id=new_id("struct"), created_at=now(), candidate_id=candidate.id,
                              path=frozen, sha256=sha, role="reference", chains=chains,
                              source={"description":"Frozen campaign seed", "campaign_seed":True,
                                      "contract_sha256":campaign.contract_sha256})
        lab.store.put(candidate, structure)
        return lab

    @classmethod
    def open(cls, root):
        return cls(Workspace.open(root))

    def get(self, object_id, cls=None):
        value = self.store.read().get(object_id)
        if value is None or (cls is not None and not isinstance(value, cls)):
            raise ValueError(f"Unknown {cls.kind if cls else 'object'}: {object_id}")
        return value

    def list(self, kind=None):
        return [item for item in self.store.read().values() if kind is None or item.kind == kind]

    def start_experiment(self, hypothesis):
        obj = Experiment(id=new_id("exp"), created_at=now(), hypothesis=text(hypothesis, "hypothesis"))
        self.store.put(obj)
        return obj

    def close_experiment(self, experiment_id, conclusion, *, abandoned=False):
        def close(state):
            obj = self._experiment(state, experiment_id)
            result = replace(obj, conclusion=text(conclusion, "conclusion"), closed_at=now(),
                             status="abandoned" if abandoned else "completed")
            return [result], result
        return self.store.transaction(close)

    @staticmethod
    def _experiment(state, experiment_id):
        obj = state.get(experiment_id)
        if not isinstance(obj, Experiment) or obj.status != "running":
            raise ValueError(f"Experiment is missing or closed: {experiment_id}")
        return obj

    def note(self, experiment_id, message, evidence_ids=()):
        obj = Note(id=new_id("note"), created_at=now(), experiment_id=experiment_id,
                   text=text(message, "text"), evidence_ids=list(evidence_ids))
        self.store.put(obj)
        return obj

    def import_evidence(self, title, source, content=""):
        self._source(source)
        obj = Evidence(id=new_id("evidence"), created_at=now(), title=text(title, "title"),
                       source=source, text=content)
        self.store.put(obj)
        return obj

    @staticmethod
    def _source(source):
        if not isinstance(source, dict) or not any(source.get(k) for k in ("url", "citation", "tool", "description")):
            raise ValueError("Source must include a URL, citation, tool or description")

    def register_batch(self, experiment_id, method, items, *, parameters=None,
                       source=None, rejected=(), job_id=None, role="design"):
        """Validate the whole batch before writing candidates, structures and set atomically."""
        from biology.structures import pdb_sequences
        self._source(source)
        target_sequence = self.workspace.context()["target"]["chain_sequences"]["A"]
        proposals = []
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Each batch item must be an object")
            sequence = text(item.get("sequence"), "sequence").upper()
            sha = hashlib.sha256(sequence.encode()).hexdigest()
            candidate = Candidate(id=f"cand-{sha[:24]}", created_at=now(), sequence=sequence, sequence_sha256=sha)
            structures = []
            if item.get("structure_file"):
                raw = Path(item["structure_file"])
                path = raw if raw.is_absolute() else self.workspace.path(str(raw))
                if path.suffix.lower() != ".pdb":
                    raise ValueError("Normalize structure with structure prepare before registering it")
                frozen, struct_sha = self.workspace.freeze(path)
                chains = pdb_sequences(self.workspace.path(frozen))
                if chains != {"A": target_sequence, "B": sequence}:
                    raise ValueError("Structure does not match campaign antigen and candidate sequence")
                origin = dict(item.get("source") or source)
                origin["input_sha256"] = struct_sha
                structure = Structure(id=new_id("struct"), created_at=now(), candidate_id=candidate.id,
                                      path=frozen, sha256=struct_sha, role=role, chains=chains, source=origin,
                                      parent_id=item.get("parent_structure_id"))
                structures.append(structure)
            member = {"candidate_id": candidate.id, "structure_id": structures[0].id if structures else None,
                      "parent_ids": list(item.get("parent_ids") or []), "source_structure_id": item.get("source_structure_id"), "source": dict(item.get("source") or source),
                      "metrics": dict(item.get("metrics") or {})}
            proposals.append((candidate, structures, member))
        batch = CandidateSet(id=new_id("set"), created_at=now(), experiment_id=experiment_id,
                             method=text(method, "method"), items=[p[2] for p in proposals],
                             parameters=dict(parameters or {}), source=source, rejected=list(rejected), job_id=job_id)
        def prepare(state):
            self._experiment(state, experiment_id)
            from .provenance import Provenance
            provenance = Provenance(self, state)
            records = []
            known = set(state)
            for candidate, structures, member in proposals:
                if candidate.id not in known:
                    records.append(candidate)
                    known.add(candidate.id)
                elif candidate.id in state and state[candidate.id].sequence != candidate.sequence:
                    raise ValueError("Candidate hash collision")
                for structure in structures:
                    if structure.role != "prediction":
                        parent = state.get(structure.parent_id)
                        inherited = (provenance.issue(parent) if isinstance(parent, Structure)
                                     and parent.candidate_id == candidate.id else None)
                        match = provenance.match(self.workspace.path(structure.path), structure.sha256, candidate.id)
                        origin = inherited or match
                        if origin:
                            structure = replace(structure, role="prediction",
                                                source=structure.source | {"prediction_origin": origin},
                                                parent_id=structure.parent_id or (match or {}).get("structure_id"))
                    records.append(structure)
            records.append(batch)
            return records, batch
        return self.store.transaction(prepare)

    def resolve(self, refs, *, structure_id=None, require_structure=True, allow_prediction=False):
        """Resolve explicit object/set IDs without choosing among ambiguous poses."""
        state = self.store.read()
        from .provenance import Provenance
        provenance = Provenance(self, state)
        selected = []
        for ref in refs:
            obj = state.get(ref)
            if isinstance(obj, CandidateSet):
                selected.extend({"candidate_id": i["candidate_id"], "structure_id": i.get("structure_id")} for i in obj.items)
            elif isinstance(obj, Structure):
                selected.append({"candidate_id": obj.candidate_id, "structure_id": obj.id})
            elif isinstance(obj, Candidate):
                options = [s for s in state.values() if isinstance(s, Structure) and s.candidate_id == obj.id
                           and (allow_prediction or not provenance.issue(s))]
                if structure_id:
                    options = [s for s in options if s.id == structure_id]
                    if not options:
                        raise ValueError("Selected structure does not belong to candidate")
                if require_structure and len(options) != 1:
                    raise ValueError(f"Candidate {obj.id} has {len(options)} eligible structures; select a Structure ID")
                selected.append({"candidate_id": obj.id, "structure_id": options[0].id if len(options) == 1 else None})
            else:
                raise ValueError(f"Expected candidate, structure or set ID: {ref}")
        result, seen = [], set()
        for item in selected:
            candidate = state[item["candidate_id"]]
            structure = state.get(item["structure_id"])
            if require_structure and structure is None:
                raise ValueError(f"Candidate {candidate.id} has no structure; use structure repack/prepare")
            if structure is not None and not allow_prediction:
                provenance.require_design(structure)
            key = (candidate.id, structure.id if structure else None)
            if key in seen:
                continue
            seen.add(key)
            if structure and file_hash(self.workspace.path(structure.path)) != structure.sha256:
                raise ValueError("Immutable structure artifact has changed")
            result.append((candidate, structure))
        return result

    def seed(self):
        structures = [s for s in self.list("structure") if s.source.get("campaign_seed")]
        return {"candidate_id": structures[0].candidate_id, "structure_id": structures[0].id} if structures else None

    def summary(self, *, include_notes=False):
        from collections import Counter
        from datetime import datetime
        state = self.store.read()
        evaluations = [x for x in state.values() if isinstance(x, Evaluation)]
        jobs = [x for x in state.values() if x.kind == "job"]
        pass_ids = {x.candidate_id for x in evaluations if x.verdict == "pass"}
        known = {x.candidate_id for x in evaluations if x.verdict in {"pass", "fail"}}
        incomplete = {x.candidate_id for x in evaluations if x.verdict == "incomplete"} - known
        from .provenance import Provenance
        provenance = Provenance(self, state)
        input_issues = {e.id: issue for e in evaluations if (issue := provenance.issue(state[e.structure_id]))}
        from .diversity import effective_sequences
        seconds = Counter()
        for job in jobs:
            if job.started_at and job.finished_at:
                seconds[job.request["operation"]] += (datetime.fromisoformat(job.finished_at) -
                                                     datetime.fromisoformat(job.started_at)).total_seconds()
        from .facts import Facts
        from .transparency import historical_notes
        facts = Facts(self, state)
        result = {"campaign": self.campaign.id, "target": self.campaign.target, "site": self.campaign.site,
                'passed_summary': facts.passed_statistics(evaluations),
                'cdr3_length_distribution': facts.cdr3_distribution(),
                "ruleset": "v4", "contract_sha256": self.campaign.contract_sha256, "seed": self.seed(),
                "objects": dict(Counter(x.kind for x in state.values())),
                "verdicts": dict(Counter(x.verdict for x in evaluations)),
                "unique_pass_candidates": len(pass_ids), "unique_evaluated_candidates": len(known),
                "incomplete_candidates": len(incomplete), "pass_rate": len(pass_ids) / len(known) if known else None,
                "input_integrity": {"affected_evaluation_ids": list(input_issues),
                                    "unaffected_unique_pass_candidates": len({e.candidate_id for e in evaluations
                                        if e.verdict == 'pass' and e.id not in input_issues})},
                "effective_pass_sequences": effective_sequences([state[c].sequence for c in pass_ids]),
                "job_execution": dict(Counter(job.execution for job in jobs)),
                "failed_rules": dict(Counter(rule for e in evaluations for rule in e.failed_rules)),
                "operation_wall_seconds": {key: round(value, 3) for key, value in seconds.items()}}
        # Automatic launch/fleet handoffs remain factual. Explicit summary queries
        # can inspect prior interpretations in a separate, visibly unverified block.
        if include_notes:
            result['unverified_historical_notes'] = historical_notes(state, self.campaign.id)
        return result
