"""Preserve prediction ancestry across file imports and coordinate normalization.

This is an input-integrity check, not an additional scientific metric. A copied
prediction remains a prediction after renumbering, formatting or rigid motion.
It cannot establish the provenance of arbitrary independently edited coordinates.
"""
from functools import lru_cache
from pathlib import Path

from .domain import Evaluation, Prediction, Structure
from kernel.utils import file_hash


@lru_cache(maxsize=1024)
def _checksum(path, signature):
    return file_hash(Path(path))


def artifact_hash(path):
    stat = path.stat()
    return _checksum(str(path), (stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns))


@lru_cache(maxsize=512)
def _backbone(path, checksum):
    from Bio.PDB import PDBParser
    import numpy as np
    model = next(iter(PDBParser(QUIET=True).get_structure("source", path)))
    # Registered complexes are normalized A/B; residue/atom serials and headers
    # are intentionally absent from the identity.
    return np.array([residue[name].coord for chain in model for residue in chain
                     if residue.id[0] == " " for name in ("N", "CA", "C", "O")], dtype=float)


def same_coordinates(left, left_sha, right, right_sha):
    if left_sha == right_sha:
        return True
    import numpy as np
    a, b = _backbone(str(left), left_sha), _backbone(str(right), right_sha)
    if a.shape != b.shape or len(a) < 3:
        return False
    a, b = a - a.mean(axis=0), b - b.mean(axis=0)
    u, _, vh = np.linalg.svd(a.T @ b)
    correction = np.eye(3)
    correction[-1, -1] = np.linalg.det(u @ vh)
    residual = np.linalg.norm(a @ (u @ correction @ vh) - b, axis=1)
    # Only PDB coordinate rounding tolerance, not a structural similarity cutoff.
    return bool(residual.max() < .005)


class Provenance:
    def __init__(self, lab, state):
        self.lab, self.state = lab, state
        self._predictions = None
        self._issues = {}

    @property
    def predictions(self):
        if self._predictions is None:
            rows = []
            seen = set()
            prediction_jobs = {p.structure_id: self.state.get(p.job_id) for p in self.state.values()
                               if isinstance(p, Prediction)}
            for obj in self.state.values():
                if isinstance(obj, Structure) and obj.role == "prediction":
                    job = prediction_jobs.get(obj.id)
                    rows.append({"candidate_id": obj.candidate_id, "created_at": getattr(job, 'started_at', None) or obj.created_at,
                                 "structure_id": obj.id, "path": obj.path, "sha256": obj.sha256})
                elif isinstance(obj, Evaluation):
                    output = obj.source.get("outputs", {}).get("output")
                    if not output:
                        continue
                    relative = str(Path(output) / "candidates" / obj.candidate_id / "prediction.pdb")
                    path = self.lab.workspace.path(relative)
                    if relative in seen or not path.is_file():
                        continue
                    seen.add(relative)
                    job = self.state.get(obj.job_id)
                    rows.append({"candidate_id": obj.candidate_id, "created_at": getattr(job, 'started_at', None) or obj.created_at,
                                 "evaluation_id": obj.id, "path": relative, "sha256": artifact_hash(path)})
            self._predictions = rows
        return self._predictions

    def match(self, path, checksum, candidate_id, before=None):
        for row in self.predictions:
            if row["candidate_id"] != candidate_id or (before and row["created_at"] > before):
                continue
            other = self.lab.workspace.path(row["path"])
            if artifact_hash(other) != row["sha256"]:
                raise ValueError("Prediction artifact has changed")
            if same_coordinates(path, checksum, other, row["sha256"]):
                # A later prediction must not invalidate an independently
                # submitted reference/design that already had these coordinates.
                for existing in self.state.values():
                    if (isinstance(existing, Structure) and existing.candidate_id == candidate_id
                            and existing.role != 'prediction' and existing.created_at < row['created_at']
                            and same_coordinates(path, checksum, self.lab.workspace.path(existing.path), existing.sha256)
                            and not self.issue(existing)):
                        return None
                return row
        return None

    def issue(self, structure, visited=None):
        if structure.id in self._issues:
            return self._issues[structure.id]
        visited = set() if visited is None else visited
        if structure.id in visited:
            return {"reason": "cyclic_structure_ancestry", "structure_id": structure.id}
        issue = None
        if structure.role == "prediction":
            issue = {"reason": "prediction_coordinates", "structure_id": structure.id}
        elif structure.source.get("prediction_origin"):
            issue = {"reason": "prediction_derived", "origin": structure.source["prediction_origin"]}
        elif structure.parent_id:
            parent = self.state.get(structure.parent_id)
            if not isinstance(parent, Structure):
                issue = {"reason": "missing_structure_parent", "structure_id": structure.parent_id}
            elif parent.candidate_id == structure.candidate_id:
                issue = self.issue(parent, visited | {structure.id})
        if issue is None:
            match = self.match(self.lab.workspace.path(structure.path), structure.sha256,
                               structure.candidate_id, before=structure.created_at)
            if match:
                issue = {"reason": "copied_prediction", "origin": match}
        self._issues[structure.id] = issue
        return issue

    def require_design(self, structure):
        if self.issue(structure):
            raise ValueError("Prediction output or its derived coordinates cannot be substituted as an original design; "
                             "use an independently submitted design/reference structure")
