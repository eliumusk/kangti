"""Audit the 15-rule reward across every report on disk. Read-only, no prediction.

Walks `runs/` for `reward-report.json`, caches one flat record per candidate, and
reports (a) per-rule pass rates, (b) per-site pass counts, (c) the near-miss
leaderboard. It never edits a threshold: the question this answers is which rules
the current designs can actually reach, so the experts can decide.

Usage: python3 tasks/tools/reward_audit.py [--cached|--collect-only]
Writes tasks/outputs/reward-audit/{candidates.tsv,reward-audit-<date>.md}.
"""
from pathlib import Path
import argparse, json, statistics, time

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'tasks/outputs/reward-audit'
CACHE = OUT / 'candidates.tsv'
COLUMNS = ('run', 'target', 'site', 'label', 'reward_version', 'report', 'id', 'status',
           'rules_passed', 'rules_total', 'failed_rules', 'unavailable_rules', 'not_evaluated_rules')


def reward_spec():
    spec = json.loads((ROOT / 'src/biology/reward.json').read_text())
    return {rule['name']: rule for rule in spec['rules']}


def site_ids():
    """target directory -> site id, from the frozen target spec."""
    sites = {}
    for path in (ROOT / 'targets').glob('*/target.json'):
        try:
            sites[path.parent.name] = json.loads(path.read_text())['targets'][0]['id']
        except (OSError, ValueError, KeyError, IndexError):
            continue
    return sites


def run_metadata():
    """run directory name -> (target, site, label).

    Older runs predate the `site` field, and a few live under `runs/archive/`, so the
    target directory is recovered from the run name when the record does not carry it.
    """
    sites = site_ids()
    meta = {}
    for path in (ROOT / 'runs').glob('*/run.json'):
        try:
            record = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        run = path.parent.name
        target = record.get('target')
        if not target:
            candidates = [name for name in sites if name in run]
            target = max(candidates, key=len) if candidates else None
        meta[run] = (target, record.get('site') or sites.get(target), record.get('label'))
    return meta


def reports():
    """One `find` for the whole tree: the report layout has drifted across batches.

    `runs/archive/` is skipped: the archived studies are kept as history, not as corpus.
    """
    import subprocess
    found = subprocess.run(['find', str(ROOT / 'runs'), '-name', 'reward-report.json'],
                           capture_output=True, text=True, check=True)
    for line in found.stdout.splitlines():
        path = Path(line)
        if 'archive' in path.relative_to(ROOT / 'runs').parts[:2]:
            continue
        yield path


def collect():
    meta = run_metadata()
    rules = reward_spec()
    rows, metrics = [], {}
    for path in reports():
        try:
            report = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if report.get('measurement_complete') is False:
            continue
        relative = path.relative_to(ROOT)
        directory = path.parent
        while directory != ROOT / 'runs' and not (directory / 'run.json').exists():
            directory = directory.parent
        run = directory.name if directory != ROOT / 'runs' else relative.parts[1]
        target, site, label = meta.get(run, (None, None, None))
        for candidate in report.get('candidates', []):
            checks = candidate.get('checks') or {}
            # A short-circuited candidate carries only the gates the funnel reached; every
            # other report still has to be complete, so partial legacy reports stay out.
            if not set(checks) <= set(rules):
                continue
            if set(checks) != set(rules) and not candidate.get('short_circuited'):
                continue
            passed = sum(1 for check in checks.values() if check.get('status') == 'pass')
            row = {
                'run': run, 'target': target, 'site': site, 'label': label,
                'reward_version': report.get('reward_version'),
                'report': str(relative), 'id': candidate.get('id'),
                'status': candidate.get('status'), 'rules_passed': passed,
                'rules_total': len(rules),
                'failed_rules': ','.join(candidate.get('failed_rules') or []),
                'unavailable_rules': ','.join(candidate.get('unavailable_rules') or []),
                'not_evaluated_rules': ','.join(candidate.get('not_evaluated_rules') or [])}
            rows.append(row)
            metrics[(str(relative), str(candidate.get('id')))] = {
                name: check.get('value') for name, check in checks.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    with CACHE.open('w') as stream:
        stream.write('\t'.join(COLUMNS) + '\n')
        for row in rows:
            stream.write('\t'.join(str(row[column]) for column in COLUMNS) + '\n')
    json.dump({f'{path}\t{name}': values for (path, name), values in metrics.items()},
              (OUT / 'metrics.json').open('w'))
    return rows, metrics


def load_cache():
    import csv
    with CACHE.open() as stream:
        rows = list(csv.DictReader(stream, delimiter='\t'))
    for row in rows:
        row['rules_passed'] = int(row['rules_passed'])
        row['rules_total'] = int(row['rules_total'])
    return rows


def load_metrics():
    return {tuple(key.split('\t')): values
            for key, values in json.loads((OUT / 'metrics.json').read_text()).items()}


def directional(best, worst, rule):
    """Which extreme of the metric is closest to satisfying the rule."""
    return {'gt': max, 'ge': max, 'eq': max,
            'lt': min, 'le': min}[rule['op']]([best, worst], key=lambda value: abs(value))


def audit(rows, metrics):
    rules = reward_spec()
    totals = {name: {'values': [], 'pass': 0} for name in rules}
    for row in rows:
        values = metrics.get((row['report'], str(row['id'])))
        if not values:
            continue
        for name, value in values.items():
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                continue
            totals[name]['values'].append(value)
        for name in rules:
            passed = name not in (row['failed_rules'] or '').split(',')
            passed = passed and name not in (row['unavailable_rules'] or '').split(',')
            passed = passed and name not in (row['not_evaluated_rules'] or '').split(',')
            totals[name]['pass'] += int(passed)
    lines = ['| rule | op | 阈值 | 已评分 | 通过 | 通过率 | 最接近值 | 距阈值 |',
             '|---|---|---|---|---|---|---|---|']
    for name, rule in rules.items():
        values = totals[name]['values']
        denominator = max(len(values), totals[name]['pass'], 1)
        if not values:
            lines.append(f"| `{name}` | {rule['op']} | {rule['threshold']} | 布尔指标 | "
                         f"{totals[name]['pass']} | – | – | – |")
            continue
        if rule['op'] in ('lt', 'le'):
            closest = min(values)
        else:
            closest = max(values)
        gap = abs(closest - rule['threshold'])
        reached = '达到' if totals[name]['pass'] else '未达到'
        lines.append(f"| `{name}` | {rule['op']} | {rule['threshold']} | {len(values)} | "
                     f"{totals[name]['pass']} | {totals[name]['pass'] / denominator:.1%} | "
                     f"{closest:g} | {gap:g}（{reached}） |")
    return lines


def satisfies(value, rule):
    return {'gt': value > rule['threshold'], 'ge': value >= rule['threshold'],
            'lt': value < rule['threshold'], 'le': value <= rule['threshold'],
            'eq': value == rule['threshold']}[rule['op']]


def single_failure(rows, metrics):
    """Candidates that fail exactly one rule: how far are they, and what would relax do?

    This is the decision aid for threshold calibration: it counts candidates that only
    miss one rule and reports the relaxing threshold that would admit the median one.
    """
    rules = reward_spec()
    groups = {}
    for row in rows:
        failed = [name for name in (row['failed_rules'] or '').split(',') if name]
        if len(failed) != 1 or failed[0] not in rules:
            continue
        values = metrics.get((row['report'], str(row['id']))) or {}
        value = values.get(failed[0])
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            groups.setdefault(failed[0], []).append(float(value))
    lines = ['| 只卡这一条的候选 | 候选数 | 该指标 min | 中位 | max | 现在的阈值 | 放宽到中位数的阈值 | 该阈值下会通过 |',
             '|---|---|---|---|---|---|---|---|']
    for name, values in sorted(groups.items(), key=lambda item: -len(item[1])):
        values.sort()
        rule = rules[name]
        median = statistics.median(values)
        relaxed = round(median, 4)
        admitted = sum(1 for value in values if satisfies(value, {'op': rule['op'], 'threshold': relaxed}))
        lines.append(f"| `{name}` | {len(values)} | {values[0]:g} | {median:g} | {values[-1]:g} | "
                     f"{rule['op']} {rule['threshold']} | {rule['op']} {relaxed} | {admitted} |")
    return lines


def site_table(rows):
    sites = {}
    for row in rows:
        entry = sites.setdefault(row['site'] or '?', {'n': 0, 'pass': 0, 'best': 0})
        entry['n'] += 1
        entry['pass'] += row['status'] == 'pass'
        entry['best'] = max(entry['best'], row['rules_passed'])
    lines = ['| site | 已评分候选 | 15/15 | 最好 rules_passed |', '|---|---|---|---|']
    for site, entry in sorted(sites.items(), key=lambda item: (-item[1]['pass'], -item[1]['best'])):
        lines.append(f"| `{site}` | {entry['n']} | {entry['pass']} | {entry['best']}/15 |")
    return lines


def near_misses(rows, limit=25):
    ranked = sorted((row for row in rows if row['rules_passed'] >= 13),
                    key=lambda row: (-row['rules_passed'], row['site'] or ''))
    lines = ['| # | site | id | passed | 未过规则 | report |', '|---|---|---|---|---|---|']
    for index, row in enumerate(ranked[:limit], 1):
        lines.append(f"| {index} | `{row['site']}` | `{row['id']}` | {row['rules_passed']}/15 | "
                     f"{row['failed_rules'] or '—'} | `{row['report']}` |")
    return lines, len(ranked)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cached', action='store_true',
                        help='reuse tasks/outputs/reward-audit/candidates.tsv instead of walking runs/ again')
    parser.add_argument('--collect-only', action='store_true', help='refresh the cache only')
    args = parser.parse_args()
    rows, metrics = (load_cache(), load_metrics()) if args.cached else collect()
    if args.collect_only:
        return 0
    passing = [row for row in rows if row['status'] == 'pass']
    misses, total_misses = near_misses(rows)
    date = time.strftime('%Y%m%d', time.gmtime())
    body = [
        f'# Reward 全库审计 {date}', '',
        f'- 已评分候选 **{len(rows)}** 条，`status=pass` **{len(passing)}** 条，'
        f'13/15 及以上 **{total_misses}** 条。',
        '- 只读审计：本文件不改任何阈值、不跑预测。指标取自各 run 的 `reward-report.json`。',
        '- 每条规则的分母是"该指标确实算出来的候选数"；缺失指标不算通过（与 reward 契约一致）。', '',
        '## 逐条规则', '']
    body += audit(rows, metrics)
    body += ['', '## 只差一条规则的近通过', '',
             '这些候选 15 项里只错 1 条，是最值得先看的；最后一列是"阈值放宽到这些候选的中位数"时的通过数。',
             '']
    body += single_failure(rows, metrics)
    body += ['', '## 按 site', '']
    body += site_table(rows)
    body += ['', '## 近通过榜（≥13/15）', '']
    body += misses
    (OUT / f'reward-audit-{date}.md').write_text('\n'.join(body) + '\n')
    print(f'{len(rows)} candidates, {len(passing)} pass, {total_misses} near-miss '
          f'-> {OUT / f"reward-audit-{date}.md"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
