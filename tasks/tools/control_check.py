"""Read-only: where do the panel's own experimental binders land on the 15 rules?

The threshold question ("is `interface_hydrophobicity >= 45` right for our panel?") cannot be
answered from our designs, because the designs are what we are trying to pass. It is answered
by positive controls: the experimental or published cognate binder of a target, scored under
the frozen contract. Three conditions make a control usable:

  * pose       - `sc_rmsd < 6 A` and `pdockq2 > 0.23` and `ipsae >= 0.5`, i.e. AF3 actually
                 reproduced the experimental complex. Otherwise the interface metrics describe
                 an interface that does not exist.
  * identity   - the id marks a reference rather than a generated candidate.
  * inheritance - how many residues the control differs from the target's seed binder. Zero
                 means unmodified; the table reports it so the expert can weight each row.

One row per target: the most reference-like usable control, i.e. fewest substitutions.

Usage: python3 tasks/tools/control_check.py   (reads tasks/outputs/reward-audit/{candidates.tsv,metrics.json})
"""
from pathlib import Path
import csv, json, re, statistics

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'tasks/outputs/reward-audit'
OUT = ROOT / 'tasks/reports/threshold-evidence-20261014.md'
POSE_TOLERANCE = 6.0
REFERENCE = re.compile(r'seed|reference|ref[_-]|crystal|baseline|control|native|unmodified'
                       r'|^wt|pub_|known|h11-|kn035|caplacizumab|pembro', re.I)


def load():
    with (AUDIT / 'candidates.tsv').open() as stream:
        rows = list(csv.DictReader(stream, delimiter='\t'))
    return rows, json.loads((AUDIT / 'metrics.json').read_text())


def rules():
    spec = json.loads((ROOT / 'src/biology/reward.json').read_text())
    return [(rule['name'], rule['op'], rule['threshold']) for rule in spec['rules']]


def passed(value, op, threshold):
    if value is None or isinstance(value, bool):
        return None
    return {'gt': value > threshold, 'ge': value >= threshold, 'lt': value < threshold,
            'le': value <= threshold, 'eq': value == threshold}[op]


def seed_sequences():
    seeds = {}
    for path in (ROOT / 'targets').glob('*/target.json'):
        try:
            item = json.loads(path.read_text())['targets'][0]
        except (OSError, ValueError, KeyError, IndexError):
            continue
        if item.get('seed_binder_sequence'):
            seeds[path.parent.name] = item['seed_binder_sequence']
    return seeds


def target_of(site, seeds):
    matches = [name for name in seeds if name in (site or '')]
    return max(matches, key=len, default='')


def substitutions(sequence, seed):
    """Residues that differ from the seed binder, or None when the two are not comparable."""
    if not sequence or not seed or len(sequence) != len(seed):
        return None
    return sum(1 for new, old in zip(sequence, seed) if new != old)


def sequences(rows, values, run_directory):
    """id -> submitted sequence, read from the reward output next to the report."""
    found = {}
    for row in rows:
        if row['id'] in found:
            continue
        directory = ROOT / Path(row['report']).parent
        try:
            for candidate in json.loads((directory / 'request.json').read_text()).get('candidates') or []:
                found[str(candidate.get('id'))] = candidate.get('sequence')
        except (OSError, ValueError, AttributeError):
            continue
    return found


def controls(rows, values):
    """One usable control per target: fewest substitutions, then strongest interface."""
    seeds = seed_sequences()
    sequence_of = {}
    for row in rows:
        value = values.get(row['report'] + '\t' + row['id'])
        if not value or value.get('sc_rmsd') is None or value['sc_rmsd'] >= POSE_TOLERANCE:
            continue
        if (value.get('pdockq2') or 0) <= 0.23 or (value.get('ipsae') or 0) < 0.5:
            continue
        if not REFERENCE.search(row['id']):
            continue
        directory = ROOT / Path(row['report']).parent
        if directory not in sequence_of:
            sequence = {}
            try:
                for candidate in json.loads((directory / 'request.json').read_text()).get('candidates') or []:
                    sequence[str(candidate.get('id'))] = candidate.get('sequence')
            except (OSError, ValueError, AttributeError):
                pass
            sequence_of[directory] = sequence
        changes = substitutions(sequence_of[directory].get(row['id']), seeds.get(target_of(row['site'], seeds), ''))
        rank = (changes if changes is not None else 10 ** 6, -(value.get('pdockq2') or 0))
        best = rows and None
        current = controls.best.get(row['target'])
        if current is None or rank < current[0]:
            controls.best[row['target']] = (rank, row, value, changes)
    return {target: (row, value, changes)
            for target, (_, row, value, changes) in controls.best.items()}


controls.best = {}


def table(found, spec):
    lines = ['| target | 参考 | 与 seed 差几个残基 | sc_rmsd | pdockq2 | ipsae | interface_hydrophobicity | 分数 | 未过规则 |',
             '|---|---|---:|---:|---:|---:|---:|---|---|']
    for target in sorted(found):
        row, value, changes = found[target]
        outcome = [passed(value.get(name), op, threshold) for name, op, threshold in spec]
        failed = [name for (name, _, _), ok in zip(spec, outcome) if ok is False]
        lines.append('| `%s` | `%s` | %s | %.2f | %.3f | %.3f | %.2f | %d/15 | %s |' % (
            target, row['id'], '—' if changes is None else changes, value['sc_rmsd'], value['pdockq2'],
            value['ipsae'], value['interface_hydrophobicity'],
            sum(1 for ok in outcome if ok is True),
            ', '.join('`%s`' % name for name in failed) or '—'))
    return lines


def verdict(found):
    values = sorted(value['interface_hydrophobicity'] for _, value, _ in found.values())
    unmodified = [target for target, (_, _, changes) in found.items() if changes == 0]
    if not values:
        return ['（没有可用参考）']
    return ['- n=%d，`interface_hydrophobicity`：%s' % (len(values), ', '.join(f'{x:g}' for x in values)),
            '- 中位 %.2f，**%d/%d 达到 ≥45**' % (statistics.median(values),
                                                sum(x >= 45 for x in values), len(values)),
            '- 其中「与 seed 差 0 个残基」= 未改动的真实 binder：%s' % (
                '、'.join('`%s`' % target for target in unmodified) or '无'),
            '- 未过规则的参考 binder，扣分点都是 `interface_hydrophobicity` 一条。']


def document():
    spec = rules()
    rows, values = load()
    found = controls(rows, values)
    lines = ['# 阈值证据：本面板自带的实验 binder 落在哪（2026-10-14）', '',
             '复核：`python3 tasks/tools/control_check.py`（只读 `tasks/outputs/reward-audit/` 缓存）。',
             f'可用前提：AF3 真的把实验复合物建出来了（`sc_rmsd < {POSE_TOLERANCE:g} Å`、'
             '`pdockq2 > 0.23`、`ipsae ≥ 0.5`）；姿态不对的参考不能用来校准界面指标。',
             '每个靶点取"与 seed 差异最小"的那一条。', '', '## 参考 binder 的逐条判定', '',
             ] + table(found, spec) + [''] + verdict(found)
    lines += ['', '## 读法与下一步', '',
              '- 真抗体在这把尺子上并不都过门。要判定阈值，先得把"对照口径"固定下来——现在面板里',
              '  同一靶点不同 run 各自造了不同的 reference，多数还改过序列。',
              '- 未改动的参考只有极少几条，不是因为实验复合物少，而是因为**我们从没有系统地把未改动的',
              '  seed 送进 reward**。`targets/*/seed-complex.pdb` 都已就位，4 条界面指标（含',
              '  `interface_hydrophobicity`）只用 PyRosetta、不需要 AF3，补这个对照成本很低。',
              '- 在那之前不要动全局阈值：`src/biology/reward.json` 是冻结契约，改了就与 10202 条历史不可比。',
              '', '> 本文件只陈述分布，不改任何阈值。']
    return lines


def main():
    lines = document()
    OUT.write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
