"""Joined observations for scientific decisions; no ranking or search policy."""
from collections import defaultdict
from functools import cached_property

from .domain import Candidate, CandidateSet, Evaluation, Measurement, Prediction, Structure
from .provenance import Provenance
from utils import read_json


class Facts:
    def __init__(self, lab, state=None):
        self.lab = lab
        self.state = lab.store.read() if state is None else state
        self.provenance = Provenance(lab, self.state)
        self.structures = defaultdict(list)
        self.evaluations = defaultdict(list)
        self.predictions = defaultdict(list)
        self.measurements = defaultdict(list)
        self.origins = defaultdict(list)
        self._measurements = {}
        for obj in self.state.values():
            if isinstance(obj, Structure):
                self.structures[obj.candidate_id].append(obj)
            elif isinstance(obj, Evaluation):
                self.evaluations[obj.structure_id].append(obj)
            elif isinstance(obj, Prediction):
                self.predictions[obj.candidate_id].append(obj)
            elif isinstance(obj, Measurement):
                self.measurements[obj.candidate_id].append(obj)
            elif isinstance(obj, CandidateSet):
                for item in obj.items:
                    self.origins[item['candidate_id']].append((obj, item))

    @cached_property
    def rules(self):
        return {r['name']: r for r in self.lab.workspace.context()['reward']['rules']}

    def measurement_error(self, evaluation):
        error = evaluation.source.get('measurement_error')
        if error or evaluation.verdict != 'incomplete':
            return error
        output = evaluation.source.get('outputs', {}).get('output')
        if not output:
            return None
        if output not in self._measurements:
            path = self.lab.workspace.path(output) / 'metrics.json'
            self._measurements[output] = {x['id']: x.get('error') for x in read_json(path).get('candidates', [])} if path.is_file() else {}
        return self._measurements[output].get(evaluation.candidate_id)

    def evaluation(self, obj):
        return {'id': obj.id, 'candidate_id': obj.candidate_id, 'structure_id': obj.structure_id,
                'verdict': obj.verdict, 'failed_rules': obj.failed_rules,
                'metrics': {name: check.get('value') for name, check in obj.checks.items()},
                'rule_modes': {name: 'advisory' if rule.get('advisory') else 'hard' for name, rule in self.rules.items()},
                'unavailable_rules': [name for name, check in obj.checks.items() if check.get('status') == 'unavailable'],
                'measurement_error': self.measurement_error(obj),
                'input_issue': self.provenance.issue(self.state[obj.structure_id])}

    def origins_for(self, candidate):
        rows, seen = [], set()
        for batch, item in self.origins[candidate.id]:
            parents = item.get('parent_ids', [])
            key = (batch.id, tuple(parents), item.get('source_structure_id'))
            if key in seen:
                continue
            seen.add(key)
            changes = []
            for cid in parents:
                parent = self.state[cid]
                equal_length = len(parent.sequence) == len(candidate.sequence)
                changes.append({'candidate_id': cid, 'equal_length': equal_length,
                                'substitutions': [{'position': i, 'from': a, 'to': b} for i, (a, b) in
                                                  enumerate(zip(parent.sequence, candidate.sequence), 1) if a != b]
                                if equal_length else None})
            rows.append({'set_id': batch.id, 'method': batch.method, 'parent_ids': parents,
                         'source_structure_id': item.get('source_structure_id'), 'changes_from_parents': changes,
                         'source': {k: v for k, v in (item.get('source') or batch.source).items()
                                    if k in {'category', 'url', 'citation', 'description', 'history'}}})
        return rows

    def comparisons(self, rows):
        """Enrich explicit detail queries using the same evidence as job feedback."""
        from .discovery import Discovery, enabled
        if not enabled(self.lab):
            return rows
        from utils import now
        discovery = Discovery(self.lab, self.state)
        references = discovery.references(now())
        cache = {}
        for row in rows:
            cid = row['candidate_id']
            if cid not in cache:
                cache[cid] = discovery.compare(cid, [r for r in references if r['sequence'] != row['sequence']])
            row['comparison_to_other_passes'] = cache[cid]
        return rows

    def select(self, refs):
        selected = set()
        if not refs:
            return None
        for ref in refs:
            obj = self.state.get(ref)
            if isinstance(obj, CandidateSet):
                selected.update((i['candidate_id'], i.get('structure_id')) for i in obj.items)
            elif isinstance(obj, Candidate):
                selected.add((obj.id, None))
            elif isinstance(obj, Structure):
                selected.add((obj.candidate_id, obj.id))
            else:
                raise ValueError('Results require candidate, structure or candidate_set IDs')
        return selected

    def rows(self, refs=()):
        selected = self.select(refs)
        rows = []
        for candidate in self.state.values():
            if not isinstance(candidate, Candidate):
                continue
            structures = [s for s in self.structures[candidate.id] if s.role != 'prediction'
                          or selected is not None and (candidate.id, s.id) in selected]
            if selected is not None:
                structures = [s for s in structures if (candidate.id, None) in selected or (candidate.id, s.id) in selected]
                if not structures and (candidate.id, None) not in selected:
                    continue
            origins = self.origins_for(candidate)
            for structure in structures or [None]:
                evaluations = sorted(self.evaluations[structure.id], key=lambda e: (e.created_at, e.id)) if structure else []
                latest = self.evaluation(evaluations[-1]) if evaluations else None
                issue = self.provenance.issue(structure) if structure else None
                rows.append({'candidate_id': candidate.id, 'sequence': candidate.sequence, 'length': len(candidate.sequence),
                             'structure_id': structure.id if structure else None, 'role': structure.role if structure else None,
                             'parent_structure_id': structure.parent_id if structure else None,
                             'ready_for_evaluation': structure is not None and issue is None, 'input_issue': issue,
                             'origins': origins, 'evaluation': latest,
                             'native_metrics': [{'set_id': b.id, 'method': b.method, 'metrics': i['metrics']}
                                                for b, i in self.origins[candidate.id] if i.get('metrics')],
                             'evaluation_ids': [e.id for e in evaluations],
                             'verdict': latest['verdict'] if latest else 'not_evaluated',
                             'failed_rules': latest['failed_rules'] if latest else [],
                             'metrics': latest['metrics'] if latest else {},
                             'predictions': [{'id': p.id, 'model': p.model, 'structure_id': p.structure_id, 'metrics': p.metrics}
                                             for p in self.predictions[candidate.id]],
                             'measurements': [{'id': m.id, 'method': m.method, 'values': m.values}
                                              for m in self.measurements[candidate.id]]})
        return rows


def select_rows(rows, query):
    """Explicit filtering/sorting shared by local observations and target history."""
    if query.get('verdict'):
        rows = [r for r in rows if r.get('verdict') == query['verdict']]
    if query.get('failed_rule'):
        rows = [r for r in rows if query['failed_rule'] in r.get('failed_rules', [])]
    if query.get('failed_count') is not None:
        count = query['failed_count']
        if type(count) is not int or count < 0:
            raise ValueError('failed_count must be a nonnegative integer')
        rows = [r for r in rows if r.get('verdict') in {'pass', 'fail'} and len(r.get('failed_rules', [])) == count]
    if query.get('sort_by'):
        parts = query['sort_by'].split('.')
        def key(row):
            for part in parts:
                row = row.get(part) if isinstance(row, dict) else None
            return row
        rows = sorted([r for r in rows if key(r) is not None], key=key, reverse=query.get('descending', False)) + [r for r in rows if key(r) is None]
    offset, limit = query.get('offset', 0), query.get('limit')
    if type(offset) is not int or offset < 0 or (limit is not None and (type(limit) is not int or limit < 1)):
        raise ValueError('offset must be nonnegative and limit must be positive')
    return rows[offset:offset + limit if limit is not None else None]
