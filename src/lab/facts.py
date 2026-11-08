"""Joined observations for scientific decisions; no ranking or search policy."""
from collections import Counter, defaultdict
from functools import cached_property
from datetime import datetime

from .domain import Candidate, CandidateSet, Evaluation, EvaluationUse, Measurement, Prediction, Structure
from .catalogue import cdr3_distribution
from .diversity import effective_sequences
from .provenance import Provenance
from .transparency import PREDICTION_MECHANISM, REPACK_MECHANISM, historical_notes, reuse_info
from kernel.utils import read_json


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
        self.uses = {}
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
            elif isinstance(obj, EvaluationUse):
                for item in obj.items:
                    self.uses[item['evaluation_id']] = item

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
        usage = self.uses.get(obj.id, reuse_info(obj, False))
        return usage | {'id': obj.id, 'candidate_id': obj.candidate_id, 'structure_id': obj.structure_id,
                'reuse_scope': 'latest_recorded_request; viewing results performs no calculation',
                'verdict': obj.verdict, 'failed_rules': obj.failed_rules,
                'metrics': {name: check.get('value') for name, check in obj.checks.items()},
                'rule_modes': {name: 'advisory' if rule.get('advisory') else 'hard' for name, rule in self.rules.items()},
                'unavailable_rules': [name for name, check in obj.checks.items() if check.get('status') == 'unavailable'],
                'measurement_error': self.measurement_error(obj),
                'input_issue': self.provenance.issue(self.state[obj.structure_id])}

    def design_input(self, structure):
        if structure is None or structure.role == 'prediction':
            return None
        method, parent = 'unknown', structure.parent_id
        for batch, item in self.origins[structure.candidate_id]:
            if item.get('structure_id') == structure.id:
                method = batch.method
                parent = parent or item.get('source_structure_id')
                break
        if structure.source.get('campaign_seed'):
            method = 'campaign seed'
        labels = {'structure.repack': 'repack (fixed backbone)',
                  'boltzgen': 'boltzgen (de novo backbone)',
                  'structure.perturb': 'perturb (rigid body pose; unchanged sequence)'}
        result = {'structure_id': structure.id, 'source_structure_id': parent,
                  'generation_method': labels.get(method, method), 'role': structure.role}
        if method == 'structure.repack':
            result['mechanism'] = REPACK_MECHANISM
        return result

    def backbone_root(self, structure_id):
        seen = set()
        while structure_id and structure_id not in seen:
            seen.add(structure_id)
            structure = self.state[structure_id]
            design = self.design_input(structure)
            parent = design.get('source_structure_id') if design else structure.parent_id
            if not parent:
                # Duplicate imports of the same root file are one known backbone.
                return structure.sha256
            structure_id = parent
        return None

    def passed_statistics(self, evaluations):
        passed = [e for e in evaluations if e.verdict == 'pass']
        grouped = defaultdict(list)
        for e in passed:
            grouped[e.candidate_id].append(e)
        structures = {e.structure_id for e in passed}
        roots = {self.backbone_root(sid) for sid in structures} - {None}
        groups, messages = [], []
        for cid, entries in grouped.items():
            sids = sorted({e.structure_id for e in entries})
            pids = sorted({e.source['prediction_id'] for e in entries if e.source.get('prediction_id')})
            if len(sids) > 1:
                groups.append({'candidate_id': cid, 'passed_structure_ids': sids, 'prediction_ids': pids})
                share = (f"sharing AF3 prediction {pids[0]}" if len(pids) == 1 and
                         all(e.source.get('prediction_id') == pids[0] for e in entries)
                         else 'prediction sharing is not established for every historical record')
                messages.append(f'[Note: {len(sids)} passed structures belong to the same sequence {cid}; {share}.]')
        return {'passed_evaluations': len(passed), 'passed_structures': len(structures),
                'unique_pass_candidates': len(grouped), 'unique_parent_backbones': len(roots),
                'backbone_count_basis': 'recorded source ancestry roots, deduplicated by root file hash; not binding modes',
                'headline': f'Passed Evaluations: {len(structures)} structures across {len(grouped)} unique candidates '
                            f'(sequences) and {len(roots)} unique parent backbones.',
                'repeated_candidate_groups': groups, 'messages': messages}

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
                pid = latest.get('prediction_id') if latest else None
                predicted = self.state.get(pid)
                model_prediction = {
                    'prediction_id': pid, 'structure_id': predicted.structure_id if predicted else None,
                    'input_type': 'sequence_only', 'model': 'af3', 'mechanism': PREDICTION_MECHANISM,
                    'metric_coordinates': {'confidence_and_ipsae': 'selected unrelaxed AF3 prediction',
                                           'geometry': 'relaxed AF3 prediction'},
                    'metrics': {k: v for k, v in (latest['metrics'] if latest else {}).items() if k != 'sc_rmsd'},
                    'identity_status': 'recorded' if pid else 'not_recorded'}
                rows.append({'candidate_id': candidate.id, 'sequence': candidate.sequence, 'length': len(candidate.sequence),
                             'design_input': self.design_input(structure), 'model_prediction': model_prediction,
                             'design_vs_prediction_consistency': {'metrics': {'sc_rmsd': latest['metrics'].get('sc_rmsd')}
                                                                  if latest else {},
                                'meaning': 'binder RMSD after aligning design antigen to unrelaxed AF3 prediction'},
                             'evaluation_reused': latest['evaluation_reused'] if latest else False,
                             'prediction_reused': latest['prediction_reused'] if latest else False,
                             'prediction_reused_from': latest['prediction_reused_from'] if latest else None,
                             'messages': latest['messages'] if latest else [],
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


def summarize(lab, include_notes=False):
    state = lab.store.read()
    evaluations = [x for x in state.values() if isinstance(x, Evaluation)]
    jobs = [x for x in state.values() if x.kind == "job"]
    pass_ids = {x.candidate_id for x in evaluations if x.verdict == "pass"}
    known = {x.candidate_id for x in evaluations if x.verdict in {"pass", "fail"}}
    incomplete = {x.candidate_id for x in evaluations if x.verdict == "incomplete"} - known
    facts = Facts(lab, state)
    input_issues = {e.id: issue for e in evaluations if (issue := facts.provenance.issue(state[e.structure_id]))}
    seconds = Counter()
    for job in jobs:
        if job.started_at and job.finished_at:
            seconds[job.request["operation"]] += (datetime.fromisoformat(job.finished_at) -
                                                  datetime.fromisoformat(job.started_at)).total_seconds()
    result = {"campaign": lab.campaign.id, "target": lab.campaign.target, "site": lab.campaign.site,
              "passed_summary": facts.passed_statistics(evaluations),
              "cdr3_length_distribution": cdr3_distribution(lab, state),
              "ruleset": "v4", "contract_sha256": lab.campaign.contract_sha256, "seed": lab.seed(),
              "objects": dict(Counter(x.kind for x in state.values())),
              "verdicts": dict(Counter(x.verdict for x in evaluations)),
              "unique_pass_candidates": len(pass_ids), "unique_evaluated_candidates": len(known),
              "incomplete_candidates": len(incomplete),
              "pass_rate": len(pass_ids) / len(known) if known else None,
              "input_integrity": {"affected_evaluation_ids": list(input_issues),
                                  "unaffected_unique_pass_candidates": len({e.candidate_id for e in evaluations
                                      if e.verdict == "pass" and e.id not in input_issues})},
              "effective_pass_sequences": effective_sequences([state[c].sequence for c in pass_ids]),
              "job_execution": dict(Counter(job.execution for job in jobs)),
              "failed_rules": dict(Counter(rule for e in evaluations for rule in e.failed_rules)),
              "operation_wall_seconds": {key: round(value, 3) for key, value in seconds.items()}}
    if include_notes:
        result["unverified_historical_notes"] = historical_notes(state, lab.campaign.id)
    return result
