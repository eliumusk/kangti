"""Page through one authorized campaign's research records, not transaction bytes."""
from ..domain import Experiment, Note
from ..facts import select_rows
from ..transparency import NOTE_WARNING


def show(history, query):
    ids = query.get('ids', [])
    if not isinstance(ids, list) or len(ids) != 1 or not isinstance(ids[0], str):
        raise ValueError('journal requires exactly one campaign ID')
    for field in ('verdict', 'failed_rule', 'failed_count', 'members', 'site', 'sort_by', 'descending'):
        if query.get(field) is not None and query[field] is not False:
            raise ValueError(f'journal does not accept {field}; use history for factual queries')
    limit = 20 if query.get('limit') is None else query['limit']
    offset = query.get('offset', 0)
    select_rows([], {'limit': limit, 'offset': offset})
    lab, state, entry = history.campaign(ids[0])
    records = sorted((obj for obj in state.values() if isinstance(obj, (Experiment, Note))),
                     key=lambda obj: (obj.created_at, obj.id))
    rows = [obj.to_dict() for obj in records[offset:offset + limit]]
    end = offset + len(rows)
    return {
        'campaign': {'id': lab.campaign.id, 'target': lab.campaign.target,
                     'site': lab.campaign.site, 'contract_sha256': lab.campaign.contract_sha256,
                     'local': entry is None, 'boundary': entry['boundary'] if entry else None},
        'warning': NOTE_WARNING, 'verified': False,
        'matching_rows': len(records), 'rows': rows,
        'next_offset': end if end < len(records) else None,
        'meaning': 'Hypotheses, notes and conclusions at the authorized journal boundary; '
                   'interpretations are not verified system facts. Ordered by record creation time.',
    }
