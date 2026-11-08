"""Factual target experience and a bounded startup view of the same evidence."""
from collections import Counter
from heapq import nlargest

from ..catalogue import cdr3_distribution
from ..domain import Candidate, Evaluation
from ..facts import Facts, select_rows
from ..history import scientific_identity


def _metadata(history):
    return {'target': history.lab.campaign.target, 'mode': history.config['mode'],
            'captured_at': history.config.get('captured_at'), 'campaigns': [],
            'unavailable': list(history.config['unavailable']),
            'deferred': history.config.get('deferred', [])}


def _campaigns(history, view, site=None):
    identity = scientific_identity(history.lab)
    for entry in [None, *history.config['sources']]:
        if site and site != (entry['site'] if entry else history.lab.campaign.site):
            continue
        cid = entry['campaign_id'] if entry else history.lab.campaign.id
        try:
            lab, state = history.source(entry) if entry else (history.lab, history.lab.store.read())
            facts = Facts(lab, state)
            compatible = (entry['scientific_identity'] if entry else identity) == identity
            evaluations = [x for x in state.values() if isinstance(x, Evaluation)]
            summary = {'campaign_id': cid, 'site': lab.campaign.site,
                       'compatible_with_current': compatible, 'contract_sha256': lab.campaign.contract_sha256,
                       'boundary': entry['boundary'] if entry else None,
                       'passed_summary': facts.passed_statistics(evaluations),
                       'cdr3_length_distribution': cdr3_distribution(lab, state),
                       'failed_rules': dict(Counter(rule for x in evaluations for rule in x.failed_rules)),
                       'unique_sequences': sum(isinstance(x, Candidate) for x in state.values()),
                       'evaluation_records': dict(Counter(x.verdict for x in evaluations)),
                       'input_issue_evaluations': sum(bool(facts.provenance.issue(state[x.structure_id]))
                                                      for x in evaluations),
                       'journal_command': f'lab show journal {cid}'}
        except (OSError, ValueError, KeyError) as exc:
            view['unavailable'].append({'campaign_id': cid, 'error': str(exc)})
            continue
        view['campaigns'].append(summary)
        yield facts, summary, entry


def show(history, query):
    limit = 50 if query.get('limit') is None else query['limit']
    offset = query.get('offset', 0)
    select_rows([], {'limit': limit, 'offset': offset})
    view, rows = _metadata(history), []
    for facts, summary, entry in _campaigns(history, view, query.get('site')):
        try:
            campaign_rows = facts.rows()
        except (OSError, ValueError, KeyError) as exc:
            view['unavailable'].append({'campaign_id': summary['campaign_id'], 'error': str(exc)})
            continue
        for row in campaign_rows:
            row.update({key: summary[key] for key in ('campaign_id', 'site', 'compatible_with_current', 'contract_sha256')})
            row['local'] = entry is None
            if entry and row['structure_id']:
                row['import_command'] = (f"lab import --kind history --campaign {summary['campaign_id']} "
                                         f"--object {row['structure_id']} --experiment <experiment-id>")
            rows.append(row)
    if query.get('ids'):
        ids = set(query['ids'])
        rows = [r for r in rows if r['candidate_id'] in ids or r['structure_id'] in ids]
    selected = select_rows(rows, query | {'limit': None, 'offset': 0})
    page = selected[offset:offset + limit]
    end = offset + len(page)
    return view | {'matching_rows': len(selected), 'rows': page,
                   'next_offset': end if end < len(selected) else None,
                   'meaning': 'Observed facts by campaign, site and submitted structure; '
                              'historical verdicts are not new evaluations.'}


def brief(history):
    """Sample recent verdicts across every authorized source without building full result rows."""
    view = _metadata(history)
    counts = {'pass': 3, 'fail': 3, 'incomplete': 2}
    examples = {verdict: [] for verdict in counts}
    for facts, summary, _ in _campaigns(history, view):
        latest = [max(entries, key=lambda e: (e.created_at, e.id)) for entries in facts.evaluations.values()]
        for verdict, count in counts.items():
            recent = nlargest(count, (e for e in latest if e.verdict == verdict), key=lambda e: (e.created_at, e.id))
            for evaluation in recent:
                row = {key: summary[key] for key in ('campaign_id', 'site', 'compatible_with_current')}
                row.update(candidate_id=evaluation.candidate_id, structure_id=evaluation.structure_id,
                           verdict=evaluation.verdict, failed_rules=evaluation.failed_rules,
                           metrics={name: check.get('value') for name, check in evaluation.checks.items()},
                           input_issue=facts.provenance.issue(facts.state[evaluation.structure_id]))
                examples[verdict].append(((evaluation.created_at, evaluation.id, summary['campaign_id']), row))
            examples[verdict] = nlargest(count, examples[verdict], key=lambda item: item[0])
    return view | {'examples': [row for group in examples.values() for _, row in group],
                   'query': 'lab show history --verdict pass; lab show history --verdict fail',
                   'meaning': 'Counts cover all authorized records; examples are recent per-structure verdicts, '
                              'not a ranking or independent families. Research logs are available through journal_command.'}
