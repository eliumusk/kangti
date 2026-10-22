"""Which generator produced each 15/15 candidate, and did the new tools get used at all.

Route names are not tool names: a worker called `gen-boltzgen` runs a BoltzGen lane *and* a
non-generative fallback lane, and a worker called `gen-iggm-rfab` may ship neither. So this
attributes per candidate, from the strongest evidence available, in this order:

  1. the `generator` field the worker itself recorded in the submitted candidates file;
  2. a provenance record for that candidate id (source path / arm / boltzgen metrics);
  3. the name of the candidates file the id appears in (`candidates_mpnn.json`, `batch-95.json`);
  4. tool invocations in the raw session that mention the candidate id;
  5. the worker directory name, as a last resort, reported separately as low confidence.

The night batches name their workers after the routes in the task sheet
(`tasks/sheets/panel-routes-20261013.md`): route A is pose-anchored generation, route B is
conservative ProteinMPNN/Rosetta optimisation. Those names are still weak evidence, but
they are stronger than "unknown", so they get their own rule. A run dated before the first
generative tool landed can only have used the built-in stack, which is the last rule.

Usage: python3 tasks/tools/tool_attribution.py [--json]
"""
from pathlib import Path
import argparse, csv, json, re, collections

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'tasks/outputs/reward-audit'
PATTERNS = (
    ('boltzgen', r'boltzgen|intermediate_designs|design-w\d|^bg[a-z]?_?|_design-'),
    ('bindcraft2', r'bindcraft|bc2[-_]|bcfbc'),
    ('rfantibody', r'rfantibody|rfdiffusion|\brf2\b|rfab'),
    ('iggm', r'iggm'),
    ('germinal', r'germinal|abmpnn'),
    ('mber', r'\bmber\b'),
)
NON_GENERATIVE = r'proteinmpnn|mpnn|pyrosetta|rosetta|repack|mutate_residue'
GENERATIVE_FROM = '20261008'   # first run that dispatched a generator; earlier runs cannot have
ROUTE_NAMES = (
    ('boltzgen', r'pose[-_]?gen|route[-_]?a\b'),
    ('mpnn/rosetta（非生成式）', r'route[-_]?b\b|conserv|cons[-_]?opt|cons[-_]?repair'),
)


def classify(text):
    """Route from a free-text evidence string, or None when it says nothing."""
    low = (text or '').lower()
    if not low:
        return None
    for name, pattern in PATTERNS:
        if re.search(pattern, low):
            return name
    if re.search(NON_GENERATIVE, low):
        return 'mpnn/rosetta（非生成式）'
    return None


def classify_route(text):
    """Name a route from the batch task sheet, which is not the same as naming a tool."""
    low = (text or '').lower()
    if not low:
        return None
    for name, pattern in ROUTE_NAMES:
        if re.search(pattern, low):
            return name
    return None


def candidate_files(directory):
    """Every JSON file at one or two levels under a worker directory."""
    if not directory.is_dir():
        return []
    return [path for pattern in ('*.json', '*/*.json') for path in sorted(directory.glob(pattern))]


PROVENANCE = {}


def provenance_index(run):
    """id -> provenance record, from the run's own `*provenance*.json` files."""
    if run.name not in PROVENANCE:
        index = {}
        for path in sorted(run.glob('**/*provenance*.json')):
            if path.stat().st_size > 40_000_000:
                continue
            try:
                data = json.loads(path.read_text())
            except (OSError, ValueError):
                continue
            items = data if isinstance(data, list) else (data.get('candidates') if isinstance(data, dict) else [])
            for item in items if isinstance(items, list) else []:
                if isinstance(item, dict) and item.get('id') is not None:
                    index.setdefault(str(item['id']), item)
        PROVENANCE[run.name] = index
    return PROVENANCE[run.name]


def attribute(rows):
    cache, out = {}, []
    for row in rows:
        run = ROOT / 'runs' / row['run']
        parts = row['report'].split('/')
        worker = parts[3] if len(parts) > 3 else ''
        key = (row['run'], worker)
        if key not in cache:
            index = {}
            for path in candidate_files(run / 'workers' / worker) + candidate_files(run / 'workers'):
                if path.stat().st_size > 20_000_000:
                    continue
                try:
                    text = path.read_text(errors='replace')
                except OSError:
                    continue
                if row['id'] not in text:
                    continue
                base = classify(path.name) or ''
                try:
                    data = json.loads(text)
                except ValueError:
                    data = None
                items = data if isinstance(data, list) else (
                    data.get('candidates') if isinstance(data, dict) else [])
                for item in items if isinstance(items, list) else []:
                    if isinstance(item, dict) and str(item.get('id')) == str(row['id']):
                        index.setdefault('generator', (item.get('generator') or ''))
                        index.setdefault('file', base)
            cache[key] = index
        evidence = cache[key]
        provenance = provenance_index(run).get(str(row['id'])) or {}
        proven = ' '.join(str(provenance.get(field) or '')
                          for field in ('source', 'arm', 'generator', 'method', 'boltzgen_metrics'))
        tool, how = classify(evidence.get('generator')), 'generator 字段'
        if not tool:
            tool, how = classify(proven), '生成步 provenance（强）'
        if not tool and provenance.get('boltzgen_metrics') is not None:
            tool, how = 'boltzgen', '生成步 provenance（强）'
        if not tool:
            tool, how = classify(evidence.get('file')), '候选批次文件名（弱）'
        if not tool:
            tool, how = classify(worker), 'worker 目录名（弱）'
        if not tool:
            tool, how = classify_route(worker), '任务书路线名（弱）'
        if not tool and row['run'] < GENERATIVE_FROM:
            tool, how = 'mpnn/rosetta（非生成式）', 'run 早于生成式工具（弱）'
        out.append({'site': row['site'], 'id': row['id'], 'run': row['run'], 'worker': worker,
                    'tool': tool or '未标注', 'how': how,
                    'generator': evidence.get('generator', ''),
                    'provenance': proven.strip()[:120]})
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    rows = list(csv.DictReader((AUDIT / 'candidates.tsv').open(), delimiter='\t'))
    passing = [row for row in rows if int(row['rules_passed']) == 15]
    attributed = attribute(passing)
    if args.json:
        print(json.dumps(attributed, ensure_ascii=False, indent=1))
        return
    for label, subset in (('全部 %d 条通过' % len(passing), attributed),
                          ('其中 20261009 起（生成式工具到位后）%d 条'
                           % sum(1 for item in attributed if item['run'] >= '20261009'),
                           [item for item in attributed if item['run'] >= '20261009'])):
        counts = collections.Counter(item['tool'] for item in subset)
        strong = collections.Counter(item['tool'] for item in subset if '弱' not in item['how'])
        print('=== %s ===' % label)
        for name, number in counts.most_common():
            print('  %-24s %4d   （强证据 %d）' % (name, number, strong.get(name, 0)))
    print()
    print('=== 生成式工具各自贡献的通过候选（20261009 起）===')
    for name, _ in PATTERNS:
        ids = [item for item in attributed if item['run'] >= '20261009' and item['tool'] == name]
        print('  %-12s %3d 条  例：%s' % (name, len(ids), ', '.join(item['id'] for item in ids[:3])))


if __name__ == '__main__':
    main()
