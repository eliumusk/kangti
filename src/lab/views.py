"""Read-only projections for agent observation; full records remain available as JSON."""
from __future__ import annotations

from collections import Counter
from functools import cached_property
import json
from .domain import CandidateSet, Evaluation, Structure
from .discovery import Discovery, enabled
from .facts import Facts


def brief_job(value):
    result = value.get('result') or {}
    summary = {key: result[key] for key in ('candidate_set_id', 'count', 'unique_candidates',
               'evaluation_ids', 'prediction_ids', 'measurement_ids', 'partial_object_ids', 'execution_evidence', 'results_command',
               'evaluation_reused', 'reused_evaluation_count', 'evaluations', 'prediction_mechanism', 'messages') if key in result}
    if 'verdicts' in result:
        summary['verdict_counts'] = dict(Counter(result['verdicts'].values()))
    if 'items' in result and 'candidate_set_id' not in result:
        summary['items'] = result['items']
    if 'result' in result:
        summary['result'] = result['result']
    error = value.get('error')
    return {k: value[k] for k in ('job_reused', 'messages') if k in value} | {'id': value['id'], 'operation': value['request']['operation'],
            'execution': value['execution'], 'phase': value['phase'], 'production': value['production'],
            'revision': value['revision'], 'result': summary,
            'error': {k: error[k] for k in ('kind','stage','message','retryable') if k in error} if error else None}


class Views:
    def __init__(self, lab, *, feedback=True):
        self.lab = lab
        self._state = None
        self.feedback = feedback

    @property
    def state(self):
        if self._state is None:
            self._state = self.lab.store.read()
        return self._state

    @cached_property
    def facts(self):
        return Facts(self.lab, self.state)

    @cached_property
    def discovery(self):
        return Discovery(self.lab, self.state) if self.feedback and enabled(self.lab) else None

    def candidate(self, value):
        cid = value['id']
        structures = [x for x in self.state.values() if isinstance(x, Structure) and x.candidate_id == cid]
        evaluations = [x for x in self.state.values() if isinstance(x, Evaluation) and x.candidate_id == cid]
        latest = max(evaluations, key=lambda e: (e.created_at, e.id), default=None)
        return {'id': cid, 'sequence': value['sequence'], 'length': len(value['sequence']),
                'structures': [{'id': s.id, 'role': s.role, 'parent_id': s.parent_id} for s in structures],
                'latest_evaluation': self.record(latest.to_dict()) if latest else None,
                'origins': self.facts.origins_for(self.state[cid]),
                'results': self.facts.rows([cid]),
                'ready_for_evaluation': any(not self.facts.provenance.issue(s) for s in structures)}

    def record(self, value):
        kind = value.get('kind')
        if kind == 'job':
            result = brief_job(value)
            feedback = self.discovery.job(value) if self.discovery else None
            return result | {'discovery': feedback} if feedback else result
        if kind == 'candidate':
            return self.candidate(value)
        if kind == 'evaluation':
            return self.facts.evaluation(self.state[value['id']]) | {
                'details': 'show evaluation <id> --format json includes rules, provenance and artifacts'}
        if kind == 'candidate_set':
            result = {key: value.get(key) for key in ('id','method','experiment_id','job_id','parameters')} | {
                'count': len(value['items']),
                'unique_candidates': len({i['candidate_id'] for i in value['items']}),
                'items': [{k: item[k] for k in ('candidate_id','structure_id','source_structure_id','parent_ids','metrics') if k in item}
                          for item in value['items']],
                'rejected': value.get('rejected', [])}
            if self.discovery:
                job = self.state.get(value.get('job_id'))
                cutoff = job.created_at if job else value['created_at']
                result['discovery'] = self.discovery.batch([i['candidate_id'] for i in value['items']], cutoff)
            return result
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
    headers = []
    if isinstance(value, dict):
        summary = value.get('summary') or value.get('passed_summary') or {}
        if summary.get('headline'):
            headers.append(summary['headline'])
        if value.get('warning'):
            headers.append(value['warning'])
        if value.get('journal_command'):
            headers.append('Research log: ' + value['journal_command'])
        for campaign in value.get('campaigns', []):
            if campaign.get('journal_command'):
                headers.append('Research log: ' + campaign['journal_command'])
        if value.get('next_offset') is not None:
            headers.append(f"Next page: --offset {value['next_offset']}")
    rows = value if isinstance(value, list) else value.get('rows', value.get('jobs', [value])) if isinstance(value, dict) else [value]
    if not rows:
        return '\n'.join(headers + ['(empty)'])
    if not all(isinstance(row,dict) for row in rows):
        return json.dumps(value, ensure_ascii=False, indent=2)
    preferred = ('id','operation','execution','phase','production','candidate_id','structure_id','verdict','failed_rules',
                 'design_input','model_prediction','design_vs_prediction_consistency',
                 'evaluation_reused','prediction_reused','prediction_reused_from','count','method','result','error',
                 'kind','created_at','experiment_id','status','hypothesis','text','conclusion','evidence_ids')
    columns = [c for c in preferred if any(c in row for row in rows)]
    if not columns:
        return json.dumps(value, ensure_ascii=False, indent=2)

    def cell(v):
        return json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else str(v) if v is not None else '-'
    return '\n'.join(headers + ['\t'.join(columns), '\n'.join('\t'.join(cell(row.get(c)) for c in columns) for row in rows)])


def notices(value):
    """Prominent notices for text renderers; structured formats keep them in JSON."""
    found = []

    def visit(node):
        if isinstance(node, dict):
            found.extend(node.get('messages', []))
            if node.get('loop_warning'):
                found.append(node['loop_warning']['message'])
            for key, child in node.items():
                if key not in {'messages', 'loop_warning'}:
                    visit(child)
        elif isinstance(node, list):
            for child in node:
                visit(child)
    visit(value)
    return list(dict.fromkeys(found))
