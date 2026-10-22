"""Read-only: prove the inference-stage short-circuit never changes a verdict.

The funnel skips the geometry stage when any of the six inference gates already fails.
The fifteen gates are a hard AND, so that skip cannot turn a pass into a fail - but the
argument is only worth as much as its re-run. This replays every cached candidate through
`rules.passes` twice, as the full judge and as the funnel, and compares the two verdicts.
It also replays the full judge against the status recorded on disk, so a silent change to
rule semantics or rounding surfaces here instead of in a number nobody re-derives.

Runs under the biology interpreter (imports `biology`), after `reward_audit.py`:
  PYTHONPATH=src assets/envs/biology/bin/python tasks/tools/short_circuit_check.py
"""
from pathlib import Path
import csv
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))

from biology.measure import GEOMETRY_RULES, INFERENCE_RULES  # noqa: E402
from biology.rules import passes  # noqa: E402

AUDIT = ROOT / 'tasks/outputs/reward-audit'


def clears(rule, value):
    """A gate passes only when its metric is present, typed right and over the threshold."""
    if isinstance(value, bool) != (type(rule["threshold"]) is bool):
        return False
    if isinstance(value, bool):
        return passes(rule, value)
    return isinstance(value, (int, float)) and passes(rule, value)


def verdict(rules, have, funnel):
    if funnel and not all(clears(rule, have.get(rule["name"]))
                          for rule in rules if rule["name"] in INFERENCE_RULES):
        return False
    return all(clears(rule, have.get(rule["name"])) for rule in rules
               if not funnel or rule["name"] in GEOMETRY_RULES)


def main():
    rules = json.loads((ROOT / 'src/biology/reward.json').read_text())["rules"]
    if INFERENCE_RULES | GEOMETRY_RULES != {rule["name"] for rule in rules}:
        raise SystemExit("stage partition does not cover the reward rules")
    metrics = json.loads((AUDIT / 'metrics.json').read_text())
    recorded = {(row['report'], str(row['id'])): row['status']
                for row in csv.DictReader((AUDIT / 'candidates.tsv').open(), delimiter='\t')}
    scanned = differences = mismatches = before_pass = after_pass = 0
    for key, values in metrics.items():
        path, identifier = key.split('\t')
        have = {name: value for name, value in values.items() if value is not None}
        scanned += 1
        before, after = verdict(rules, have, False), verdict(rules, have, True)
        before_pass += before
        after_pass += after
        differences += before != after
        wanted = 'pass' if before else 'fail'
        got = recorded.get((path, identifier))
        mismatches += got in ('pass', 'fail') and got != wanted
    print(f"candidates scanned            : {scanned}")
    print(f"full-judge pass               : {before_pass}")
    print(f"funnel pass                   : {after_pass}")
    print(f"verdict differences           : {differences}")
    print(f"replay vs recorded mismatches : {mismatches}")
    return 1 if (differences or mismatches) else 0


if __name__ == '__main__':
    raise SystemExit(main())
