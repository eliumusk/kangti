"""Per-candidate IMGT CDR profiles from recorded numbering; observed facts only."""
from collections import Counter
from functools import lru_cache
from pathlib import Path

from biology.numbering import mapping
from kernel.utils import read_json
from .domain import Candidate, Evaluation, Job
from .provenance import Provenance


def cdr_profile(sequence, annotation):
    raw = annotation['raw']
    mapping(sequence, raw)  # Require complete, canonical IMGT heavy-chain numbering.
    regions = ((27, 38), (56, 65), (105, 117))
    profile = tuple(''.join(aa for (position, _), aa in raw['numbering']
                            if aa != '-' and start <= position <= end) for start, end in regions)
    if any(not cdr for cdr in profile):
        raise ValueError('Numbering has an empty CDR')
    return profile


@lru_cache(maxsize=4096)
def _read_profile(path, sequence, signature):
    return cdr_profile(sequence, read_json(Path(path)))


class Catalogue:
    """One campaign at an explicit state; references never cross its frozen boundary."""
    def __init__(self, lab, state):
        self.lab, self.state = lab, state
        self.candidates = {o.id: o for o in state.values() if isinstance(o, Candidate)}
        self.evaluations = sorted((o for o in state.values() if isinstance(o, Evaluation)),
                                  key=lambda e: (e.created_at, e.id))
        self.provenance = Provenance(lab, state)
        self.profiles = {}
        self.by_candidate = {}
        for evaluation in self.evaluations:
            self.by_candidate.setdefault(evaluation.candidate_id, []).append(evaluation)

    def valid(self, evaluation):
        return not self.provenance.issue(self.state[evaluation.structure_id])

    def profile(self, candidate_id):
        if candidate_id in self.profiles:
            return self.profiles[candidate_id]
        sequence = self.candidates[candidate_id].sequence
        for evaluation in self.by_candidate.get(candidate_id, []):
            output = evaluation.source.get('outputs', {}).get('output')
            if evaluation.candidate_id != candidate_id or not output:
                continue
            path = self.lab.workspace.path(output) / 'candidates' / candidate_id / 'numbering.json'
            if not path.is_file():
                continue
            try:
                stat = path.stat()
                value = _read_profile(str(path), sequence, (stat.st_ino, stat.st_size, stat.st_mtime_ns))
                self.profiles[candidate_id] = value
                return value
            except (ValueError, KeyError, TypeError):
                continue
        # inspect --number is also a trusted numbering result, without a V4 verdict.
        for obj in self.state.values():
            if isinstance(obj, Job) and obj.request.get('operation') == 'inspect.input':
                for item in obj.result.get('items', []):
                    if item.get('candidate_id') == candidate_id and item.get('numbering'):
                        try:
                            value = cdr_profile(sequence, item['numbering'])
                            self.profiles[candidate_id] = value
                            return value
                        except (ValueError, KeyError, TypeError):
                            pass
        self.profiles[candidate_id] = None
        return None

    def passed(self, before=None):
        return {e.candidate_id for e in self.evaluations if e.verdict == 'pass'
                and (before is None or e.created_at < before) and self.valid(e)}


def cdr3_distribution(lab, state):
    counts = Counter()
    unknown = 0
    catalogue = Catalogue(lab, state)
    for cid in catalogue.candidates:
        profile = catalogue.profile(cid)
        if profile is None:
            unknown += 1
        else:
            counts[str(len(profile[2]))] += 1
    return {'unique_candidates_by_length': dict(counts), 'unknown_candidates': unknown,
            'basis': 'observed IMGT numbering; no inferred lengths or new computation'}
