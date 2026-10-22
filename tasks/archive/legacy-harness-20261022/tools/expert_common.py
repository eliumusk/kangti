"""Shared, read-only readers for the expert-facing review package.

One place that knows how to turn a reward directory into what a reviewer needs: the
submitted sequence and structure, the site's seed binder, the rule set, and the audit
cache. The package itself is built by `tasks/tools/expert_review.py`; this module only reads.
"""
from pathlib import Path
from difflib import SequenceMatcher
import csv, json

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'tasks/outputs/reward-audit'


def reward_rules():
    spec = json.loads((ROOT / 'src/biology/reward.json').read_text())
    return [rule for rule in spec['rules']]


def seed_sequences():
    """target directory -> seed binder sequence, for a novelty readout."""
    seeds = {}
    for path in (ROOT / 'targets').glob('*/target.json'):
        try:
            item = json.loads(path.read_text())['targets'][0]
        except (OSError, ValueError, KeyError, IndexError):
            continue
        if item.get('seed_binder_sequence'):
            seeds[path.parent.name] = item['seed_binder_sequence']
    return seeds


def candidate_metadata(report_path):
    """id -> {sequence, generator, structure_file} from the reward invocation.

    `candidates` in the invocation is relative to the run directory, not the repository.
    """
    found = {}
    run_directory = ROOT / 'runs' / report_path.relative_to(ROOT / 'runs').parts[0]
    for invocation in sorted(report_path.parent.glob('attempt-*/invocation.json')):
        try:
            arguments = json.loads(invocation.read_text())['arguments']
            candidates = json.loads((run_directory / arguments['candidates']).read_text())
        except (OSError, ValueError, KeyError):
            continue
        for candidate in candidates:
            found.setdefault(candidate['id'], candidate)
    return found


def identity(first, second):
    matcher = SequenceMatcher(None, first, second, autojunk=False)
    return round(matcher.ratio(), 4), matcher.get_matching_blocks()


def classify(sequence, seed):
    """Similarity to the site's seed binder: a reading of how much of the binding
    solution is inherited versus designed, not a claim about the design route."""
    if not seed:
        return 'unknown', None, None
    ratio, blocks = identity(sequence, seed)
    if len(sequence) == len(seed):
        substitutions = sum(1 for a, b in zip(sequence, seed) if a != b)
        return ('seed_relative' if ratio >= 0.9 else 'novel'), substitutions, ratio
    return ('seed_length_changed' if ratio >= 0.8 else 'novel'), None, ratio


def load_rows():
    with (AUDIT / 'candidates.tsv').open() as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def load_metrics():
    return {tuple(key.split('\t')): value
            for key, value in json.loads((AUDIT / 'metrics.json').read_text()).items()}
