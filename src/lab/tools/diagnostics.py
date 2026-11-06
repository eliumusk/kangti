"""Execution evidence from pinned adapter protocols, separate from scientific filters."""
from collections import Counter
from pathlib import Path
import re


def germinal_execution(directory, summary):
    """Parse explicit crash markers emitted by the pinned Germinal wrapper.

    CUDA diagnostic warnings alone are not enough to call an attempt failed.
    The wrapper's caught-exception markers are authoritative execution failures.
    """
    log = Path(directory) / 'logs/stdout.jsonl'
    counts = Counter()
    messages = {}
    if log.exists():
        for line in log.read_text(errors='replace').splitlines():
            match = re.search(r'\[kangti\] (design|filter) crash; (?:skipping trajectory|rejecting this trajectory): (.+)', line)
            if match:
                stage, message = match.groups()
                counts[stage] += 1
                messages.setdefault(stage, message[:500])
    attempted = re.search(r'after (\d+) attempted trajectories', summary or '')
    return {'attempted_trajectories': int(attempted[1]) if attempted else None,
            'errors': [{'stage':stage,'count':count,'message':messages[stage]} for stage,count in counts.items()],
            'evidence_log': 'logs/stdout.jsonl'}
