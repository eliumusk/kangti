"""Summarise the overnight batches and compare the two task sheets.

Reads the refreshed audit cache (tasks/outputs/reward-audit/candidates.tsv) plus each run's
label, and writes tasks/reports/report-20261014-night.md: per-site outcome for the `night-*`
batches, and the same numbers for the older task sheet for comparison.

Run after tasks/tools/reward_audit.py: python3 tasks/tools/night_summary.py
"""
from pathlib import Path
import collections, csv, json, time

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'tasks/outputs/reward-audit/candidates.tsv'

OLD_SHEET = {'panel2', 'panel10', 'panel2b'}


def main():
    rows = list(csv.DictReader(AUDIT.open(), delimiter='\t'))
    labels = {}
    for path in (ROOT / 'runs').glob('*/run.json'):
        try:
            record = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        labels[path.parent.name] = record.get('label') or ''

    def sheet(label):
        if label.startswith('night'):
            return '新任务书（两路线 + 姿态锚定）'
        if label in OLD_SHEET or label.startswith('panel'):
            return '旧任务书（只推生成式工具）'
        return '其他/早期'

    groups = collections.defaultdict(lambda: {'candidates': 0, 'pass': 0, 'near': 0})
    sites = collections.defaultdict(lambda: {'candidates': 0, 'pass': 0, 'best': 0})
    for row in rows:
        if row['label'] in (None, 'None', ''):
            label = labels.get(row['run'], '')
        else:
            label = row['label']
        group = groups[sheet(label)]
        group['candidates'] += 1
        group['pass'] += row['status'] == 'pass'
        group['near'] += int(row['rules_passed']) >= 14
        if label.startswith('night'):
            entry = sites[row['site'] or '?']
            entry['candidates'] += 1
            entry['pass'] += row['status'] == 'pass'
            entry['best'] = max(entry['best'], int(row['rules_passed']))

    lines = [f'# 夜批结果（{time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())} 刷新）', '',
             '## 两个任务书口径对比', '',
             '| 口径 | 已评分候选 | 15/15 | ≥14/15 | 通过率 |', '|---|---|---|---|---|']
    for name, group in sorted(groups.items()):
        rate = group['pass'] / group['candidates'] if group['candidates'] else 0
        lines.append(f"| {name} | {group['candidates']} | **{group['pass']}** | {group['near']} | {rate:.2%} |")
    lines += ['', '## 夜批（label `night-*`）按 site', '',
              '| site | 已评分候选 | 15/15 | 最好 rules_passed |', '|---|---|---|---|']
    for site, entry in sorted(sites.items(), key=lambda item: (-item[1]['pass'], -item[1]['best'])):
        lines.append(f"| `{site}` | {entry['candidates']} | {entry['pass']} | {entry['best']}/15 |")
    totals = {'candidates': sum(e['candidates'] for e in sites.values()),
              'pass': sum(e['pass'] for e in sites.values())}
    lines += ['', f"夜批合计：**{totals['candidates']} 条已评分 / {totals['pass']} 条 15/15**。",
              '',
              '注意：旧口径的通过候选几乎全部集中在 `arc-nl` 一个 site，比较通过率时请把 site 拆开看。',
              '', '数字来源：`tasks/outputs/reward-audit/candidates.tsv`（由 `tasks/tools/reward_audit.py` 重扫 runs/ 得到）。',
              '阈值未改动；逐规则分布见 `tasks/outputs/reward-audit/reward-audit-*.md`。', '']
    (ROOT / 'tasks/reports/report-20261014-night.md').write_text('\n'.join(lines))
    print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
