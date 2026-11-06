"""Read-only projections for agent observation; full records remain available as JSON."""
from __future__ import annotations

from collections import Counter
import json
from .domain import CandidateSet, Evaluation, Structure


def brief_job(value):
    result = value.get('result') or {}
    summary = {key: result[key] for key in ('candidate_set_id', 'count', 'unique_candidates',
               'evaluation_ids', 'prediction_ids', 'measurement_ids', 'partial_object_ids', 'execution_evidence') if key in result}
    if 'verdicts' in result:
        summary['verdict_counts'] = dict(Counter(result['verdicts'].values()))
    if 'items' in result and 'candidate_set_id' not in result:
        summary['items'] = result['items']
    if 'result' in result:
        summary['result'] = result['result']  # environment-check evidence, not provenance
    error = value.get('error')
    return {'id': value['id'], 'operation': value['request']['operation'],
            'execution': value['execution'], 'phase': value['phase'], 'production': value['production'],
            'revision': value['revision'], 'result': summary,
            'error': {k: error[k] for k in ('kind','stage','message','retryable') if k in error} if error else None}


class Views:
    def __init__(self, lab):
        self.lab = lab
        self._state = None

    @property
    def state(self):
        if self._state is None:
            self._state = self.lab.store.read()
        return self._state

    def candidate(self, value):
        cid = value['id']
        structures = [x for x in self.state.values() if isinstance(x, Structure) and x.candidate_id == cid]
        evaluations = [x for x in self.state.values() if isinstance(x, Evaluation) and x.candidate_id == cid]
        latest = max(evaluations, key=lambda e: (e.created_at, e.id), default=None)
        origins = []
        for batch in self.state.values():
            if isinstance(batch, CandidateSet):
                for item in batch.items:
                    if item['candidate_id'] == cid:
                        origins.append({'set_id': batch.id, 'method': batch.method,
                                        'parent_ids': item.get('parent_ids', []),
                                        'source_structure_id': item.get('source_structure_id')})
        return {'id': cid, 'sequence': value['sequence'], 'length': len(value['sequence']),
                'structures': [{'id': s.id, 'role': s.role, 'parent_id': s.parent_id} for s in structures],
                'latest_evaluation': self.record(latest.to_dict()) if latest else None,
                'origins': origins,
                'ready_for_evaluation': any(s.role != 'prediction' for s in structures)}

    def record(self, value):
        kind = value.get('kind')
        if kind == 'job':
            return brief_job(value)
        if kind == 'candidate':
            return self.candidate(value)
        if kind == 'evaluation':
            return {key: value.get(key) for key in ('id','candidate_id','structure_id','verdict','failed_rules')} | {
                'metrics': {name: c.get('value') for name,c in value.get('checks',{}).items() if isinstance(c,dict)},
                'details': 'show evaluation <id> --format json includes rules, provenance and artifacts'}
        if kind == 'candidate_set':
            return {key: value.get(key) for key in ('id','method','experiment_id','job_id','parameters')} | {
                'count': len(value['items']),
                'unique_candidates': len({i['candidate_id'] for i in value['items']}),
                'items': [{k: item[k] for k in ('candidate_id','structure_id','source_structure_id','parent_ids','metrics') if k in item}
                          for item in value['items']],
                'rejected': value.get('rejected', [])}
        if kind == 'structure':
            return {key: value.get(key) for key in ('id','candidate_id','role','parent_id','path','sha256')} | {
                'chain_lengths': {k:len(v) for k,v in value.get('chains',{}).items()}}
        if kind in {'measurement','prediction'}:
            keys = ('id','candidate_id','structure_id','model','method','metrics','values','definitions','input_structure_id')
            return {k:value[k] for k in keys if k in value}
        return value

    def project(self, value):
        if isinstance(value, list):
            return [self.project(v) for v in value]
        if isinstance(value, dict):
            if 'kind' in value:
                return self.record(value)
            if 'jobs' in value and 'cursor' in value:
                return value | {'jobs': self.project(value['jobs'])}
        return value


def table(value):
    """A compact visual representation; IDs stay complete and copyable."""
    rows = value if isinstance(value, list) else value.get('jobs') if isinstance(value,dict) and 'jobs' in value else [value]
    if not rows:
        return '(empty)'
    if not all(isinstance(row,dict) for row in rows):
        return json.dumps(value, ensure_ascii=False, indent=2)
    preferred = ('id','operation','execution','phase','production','candidate_id','structure_id','verdict','failed_rules','count','method','result','error')
    columns = [c for c in preferred if any(c in row for row in rows)]
    if not columns:
        return json.dumps(value, ensure_ascii=False, indent=2)
    def cell(v):
        return json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else str(v) if v is not None else '-'
    return '\t'.join(columns) + '\n' + '\n'.join('\t'.join(cell(row.get(c)) for c in columns) for row in rows)
