"""Per-target factual experience, projected from explicitly scoped journal prefixes."""
from collections import Counter
from copy import deepcopy
from functools import lru_cache
import os
from pathlib import Path

from .domain import Candidate, Evaluation, Job, Structure, TERMINAL_STATES
from .facts import Facts, select_rows
from .store import Store
from kernel.utils import digest, now, read_json, write_json


def scientific_identity(lab):
    context = lab.workspace.context()
    target = context['target']
    return digest({'reward': context['reward'],
                   'target': {k: target.get(k) for k in ('id', 'chain_sequences', 'hotspot_chain', 'hotspots',
                                                       'cdr_positions', 'cdr3_positions')},
                   'calculator': context.get('calculator')})


def discover(roots):
    seen = set()
    for base in roots:
        pending = [(Path(base).resolve(), 0)]
        while pending:
            path, depth = pending.pop()
            if path in seen:
                continue
            seen.add(path)
            if (path / 'lab.json').is_file():
                yield path
                continue
            # Supported layouts include root/campaign and root/fleet/target/campaign.
            # Never traverse molecular output trees just to discover campaign headers;
            # an owner can select a deeper root explicitly for another layout.
            if depth == 3 or not path.is_dir():
                continue
            excluded = {'artifacts', 'scratch', 'jobs', 'launches', 'assets', '.git', 'infrastructure',
                        'measurements', 'inputs', 'outputs', 'output', 'logs', 'af3'}
            with os.scandir(path) as entries:
                children = sorted(Path(e.path) for e in entries if e.name not in excluded
                                  and e.is_dir(follow_symlinks=False))
            pending.extend((child, depth + 1) for child in reversed(children))


def configure(lab, mode='shared', roots=None):
    """Owner/launcher only. The Agent cannot broaden its history scope via API."""
    from kernel.config import ROOT
    from .lab import Lab
    if mode not in {'shared', 'isolated'}:
        raise ValueError('history mode must be shared or isolated')
    if roots is None:
        roots = [ROOT / 'runs'] if lab.workspace.root.is_relative_to(ROOT / 'runs') else [lab.workspace.root.parent]
    sources, unavailable, deferred = [], [], []
    if mode == 'shared':
        for path in discover(roots):
            if path == lab.workspace.root:
                continue
            try:
                config = read_json(path / 'lab.json')
                if config.get('schema_version') != 2:
                    continue
                campaign = config['campaign']
                if campaign['target'] != lab.campaign.target or campaign['kind'] != 'experiment':
                    continue
                other = Lab.open(path)
                boundary = other.store.boundary()
                active_jobs = any(isinstance(x, Job) and x.execution not in TERMINAL_STATES for x in other.store.read().values())
                active_sessions = any(read_json(p).get('status') in {'running', 'starting'}
                                      for p in (path / 'launches').glob('*/launch.json'))
                if active_jobs or active_sessions:
                    deferred.append({'campaign_id': other.campaign.id, 'reason': 'campaign_still_active'})
                    continue
                sources.append({'campaign_id': other.campaign.id, 'path': str(path),
                                'site': other.campaign.site, 'contract_sha256': other.campaign.contract_sha256,
                                'scientific_identity': scientific_identity(other), 'boundary': boundary})
            except (OSError, ValueError, KeyError) as exc:
                unavailable.append({'path': str(path), 'error': str(exc)})
    value = {'version': 1, 'target': lab.campaign.target, 'mode': mode, 'captured_at': now(),
             'sources': sources, 'unavailable': unavailable, 'deferred': deferred}
    write_json(lab.workspace.root / 'inputs/history.json', value)
    return value


def install_scope(lab, source):
    """Owner-supplied frozen history selection for paired or held-out experiments."""
    value = read_json(source)
    if value.get('version') != 1 or value.get('target') != lab.campaign.target or value.get('mode') not in {'shared', 'isolated'}:
        raise ValueError('Frozen history scope does not match this target')
    probe = History(lab)
    probe.config = value
    for entry in value['sources']:
        if Path(entry['path']).resolve() == lab.workspace.root:
            raise ValueError('Frozen external history cannot refer to the current campaign')
        probe.source(entry)
    write_json(lab.workspace.root / 'inputs/history.json', value)
    return value


@lru_cache(maxsize=32)
def _read_prefix(path, sequence, checksum, signature):
    return Store(Path(path)).read_at({'sequence': sequence, 'sha256': checksum})


class History:
    def __init__(self, lab):
        self.lab = lab
        path = lab.workspace.root / 'inputs/history.json'
        self.config = read_json(path) if path.is_file() else {
            'version': 1, 'target': lab.campaign.target, 'mode': 'unconfigured', 'sources': [], 'unavailable': []}
        if self.config['target'] != lab.campaign.target or self.config['version'] != 1:
            raise ValueError('History scope differs from this campaign')

    def source(self, entry):
        from .lab import Lab
        other = Lab.open(entry['path'])
        if (other.campaign.id != entry['campaign_id'] or other.campaign.target != self.lab.campaign.target
                or other.campaign.contract_sha256 != entry['contract_sha256']):
            raise ValueError('History source identity has changed')
        stat = other.workspace.journal_path.stat()
        bound = entry['boundary']
        state = deepcopy(_read_prefix(str(other.workspace.root), bound['sequence'], bound['sha256'],
                                      (stat.st_ino, stat.st_size, stat.st_mtime_ns)))
        return other, state

    def show(self, query):
        rows, campaigns = [], []
        from .transparency import historical_notes, NOTE_WARNING
        notes = []
        unavailable = list(self.config['unavailable'])
        identity = scientific_identity(self.lab)
        entries = [None, *self.config['sources']]
        for entry in entries:
            if query.get('site') and query['site'] != (entry['site'] if entry else self.lab.campaign.site):
                continue
            try:
                other, state = self.source(entry) if entry else (self.lab, self.lab.store.read())
                facts = Facts(other, state)
                campaign = other.campaign
                compatible = (entry['scientific_identity'] if entry else identity) == identity
                notes.extend(historical_notes(state, campaign.id)['items'])
                campaigns.append({'campaign_id': campaign.id, 'site': campaign.site,
                                  'compatible_with_current': compatible, 'contract_sha256': campaign.contract_sha256,
                                  'boundary': entry['boundary'] if entry else None,
                                  'passed_summary': facts.passed_statistics([x for x in state.values() if isinstance(x, Evaluation)]),
                                  'cdr3_length_distribution': facts.cdr3_distribution(),
                                  'failed_rules': dict(Counter(rule for x in state.values() if isinstance(x, Evaluation)
                                                               for rule in x.failed_rules)),
                                  'unique_sequences': sum(isinstance(x, Candidate) for x in state.values()),
                                  'evaluation_records': dict(Counter(x.verdict for x in state.values() if isinstance(x, Evaluation))),
                                  'input_issue_evaluations': sum(bool(facts.provenance.issue(state[x.structure_id]))
                                                                for x in state.values() if isinstance(x, Evaluation))})
                for row in facts.rows():
                    row.update(campaign_id=campaign.id, site=campaign.site,
                               compatible_with_current=compatible, contract_sha256=campaign.contract_sha256,
                               local=entry is None)
                    if entry and row['structure_id']:
                        row['import_command'] = (f"lab import --kind history --campaign {campaign.id} "
                                                 f"--object {row['structure_id']} --experiment <experiment-id>")
                    rows.append(row)
            except (OSError, ValueError, KeyError) as exc:
                unavailable.append({'campaign_id': entry['campaign_id'] if entry else self.lab.campaign.id, 'error': str(exc)})
        if query.get('ids'):
            ids = set(query['ids'])
            rows = [r for r in rows if r['candidate_id'] in ids or r['structure_id'] in ids]
        # Counts are before pagination; callers explicitly choose filters/ranking.
        selected = select_rows(rows, query | {'limit': None, 'offset': 0})
        return {'target': self.lab.campaign.target, 'mode': self.config['mode'],
                'unverified_historical_notes': {'warning': NOTE_WARNING, 'verified': False, 'items': notes},
                'captured_at': self.config.get('captured_at'), 'campaigns': campaigns, 'unavailable': unavailable,
                'deferred': self.config.get('deferred', []),
                'matching_rows': len(selected), 'rows': select_rows(selected, {'offset': query.get('offset', 0),
                                                                           'limit': 50 if query.get('limit') is None else query['limit']}),
                'meaning': 'Observed facts by campaign, site and submitted structure; historical verdicts are not new evaluations.'}

    def brief(self):
        view = self.show({'limit': 1000000})
        examples = []
        for verdict, count in [('pass', 3), ('fail', 3), ('incomplete', 2)]:
            selected = [r for r in view['rows'] if r['verdict'] == verdict][-count:]
            examples.extend({k: r[k] for k in ('campaign_id', 'site', 'candidate_id', 'structure_id',
                                              'verdict', 'failed_rules', 'metrics', 'input_issue',
                                              'compatible_with_current')} for r in selected)
        return {k: view[k] for k in ('target', 'mode', 'captured_at', 'campaigns', 'unavailable', 'deferred')} | {
            'examples': examples, 'query': 'lab show history --verdict pass; lab show history --verdict fail',
            'meaning': 'Facts captured before this session, plus this campaign; no learned summaries or prescribed actions.'}

    def import_object(self, campaign_id, object_id, experiment):
        entry = next((e for e in self.config['sources'] if e['campaign_id'] == campaign_id), None)
        if entry is None:
            raise ValueError('Campaign is outside the configured target history scope')
        other, state = self.source(entry)
        obj = state.get(object_id)
        if not isinstance(obj, (Candidate, Structure)):
            raise ValueError('History import requires a candidate or structure in the captured history')
        candidate = obj if isinstance(obj, Candidate) else state[obj.candidate_id]
        origins = Facts(other, state).origins_for(candidate)
        source = {'description': 'Explicit import from target experience pool', 'category': 'imported',
                  'history': {'campaign_id': campaign_id, 'object_id': object_id, 'boundary': entry['boundary'],
                              'contract_sha256': other.campaign.contract_sha256,
                              'candidate_id': candidate.id,
                              'parent_ids': sorted({p for origin in origins for p in origin['parent_ids']}),
                              'methods': sorted({origin['method'] for origin in origins})}}
        item = {'sequence': candidate.sequence}
        role = 'reference'
        if isinstance(obj, Structure):
            from .provenance import Provenance
            from kernel.utils import file_hash
            path = other.workspace.path(obj.path)
            if file_hash(path) != obj.sha256:
                raise ValueError('Historical structure has changed')
            item['structure_file'] = str(path)
            issue = Provenance(other, state).issue(obj)
            role = 'prediction' if issue else obj.role
            if issue:
                source['prediction_origin'] = issue
        batch = self.lab.register_batch(experiment, 'imported', [item], source=source, role=role)
        return batch.to_dict()
