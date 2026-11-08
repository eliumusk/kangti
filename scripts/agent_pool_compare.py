"""Compare schema-2 campaign outcomes and actual job durations."""
from collections import Counter
from datetime import datetime
import argparse
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab import Lab
from lab.facts import summarize
from kernel.utils import write_json


def summarize(root):
    lab = Lab.open(root)
    jobs = lab.list('job')
    seconds = Counter()
    for job in jobs:
        if job.started_at and job.finished_at:
            seconds[job.request['operation']] += (datetime.fromisoformat(job.finished_at) - datetime.fromisoformat(job.started_at)).total_seconds()
    return summarize(lab) | {'root': str(root.resolve()),
        'job_status': dict(Counter(job.execution for job in jobs)),
        'operation_wall_seconds': {k: round(v, 3) for k, v in seconds.items()},
        'note': 'Wall times include waiting; this is not a causal scientific-quality comparison.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--first', type=Path, required=True)
    p.add_argument('--second', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    result = {'first': summarize(args.first), 'second': summarize(args.second)}
    write_json(args.output, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
