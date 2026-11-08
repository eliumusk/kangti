"""Session-scoped repetition feedback, independent of scientific and job records."""
import os
import socket

from kernel.utils import digest, read_json, write_json
from biology.prediction_cache import locked


def state_signature(lab):
    state = []
    for obj in lab.store.read().values():
        if obj.kind == 'evaluation_use':
            continue  # observing/reusing evidence is not a scientific state change
        if obj.kind == 'job':
            # Heartbeats/revisions alone do not make repeated polling productive.
            state.append((obj.id, obj.execution, obj.phase, obj.production, obj.result, obj.error,
                          obj.cancellation_requested))
        else:
            state.append((obj.id, obj.status) if obj.kind == 'experiment' else obj.id)
    return digest(state)


def observe(lab, command, before, session_id=None):
    session_id = session_id or os.environ.get('KANGTI_LAB_SESSION_ID') or f'{socket.gethostname()}:{os.getsid(0)}'
    after = state_signature(lab)
    directory = lab.workspace.root / 'jobs/interactions'
    key = digest(session_id)
    fingerprint = digest(command)
    with locked(directory, [key]):
        path = directory / (key + '.json')
        prior = read_json(path) if path.is_file() else {}
        repeated = prior.get('command') == fingerprint and prior.get('state') == before == after
        count = prior.get('count', 0) + 1 if repeated else 1
        write_json(path, {'command': fingerprint, 'state': after, 'count': count})
    if count < 3:
        return None
    return {'consecutive_count': count, 'state_changed': False,
            'message': f'[LOOP WARNING] You have executed this exact command {count} times consecutively '
                       'with no state change. Please review the existing output above and choose a different action.'}
