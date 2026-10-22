"""Build the expert review package: results, the tool calls behind each antibody, and the prompts.

The audience is a biology expert who has to judge whether a candidate that clears the 15-rule
reward is worth wet-lab time. So the package answers exactly three questions and nothing else:

  1. 直接的结果  - `results.tsv` (every 15/15 row) + one page per candidate in `candidates/`.
  2. workflow    - the tool calls that actually produced that antibody, read from the raw codex
                   session rollout, plus the run's own step records. No reconstruction from prose.
  3. 提示词      - `prompts/`, the exact text the agents were given, plus the per-run hashes.

Answers are quoted from disk. Where a design step left no separate record, the card says so
instead of narrating a route that cannot be checked.

Usage: python3 tasks/tools/expert_review.py [--cards 60] [--date YYYYMMDD] [--output PATH]
                                            [--labels LABEL[,LABEL...]]

The package date defaults to today (UTC) and the output directory to
`tasks/outputs/expert-review-<date>`; both are overridable. An existing output directory is
rebuilt in place, except the archived `expert-review-20261014` package, which is only touched
when explicitly named via `--date 20261014` or `--output`.

`--labels` restricts every candidate-derived file in the package (results, cards, pass rates,
near-miss, prompts, workflows, attribution, tool chains) to rows of the audit cache whose
`label` matches exactly; the default output directory then gains a label slug. The real-antibody
`controls/` stay global. With no match the run aborts instead of writing an empty package.
"""
from pathlib import Path
import argparse, collections, csv, json, re, shutil, time
from difflib import SequenceMatcher

import control_check
import expert_common as common
import reward_audit
import tool_attribution

ROOT = common.ROOT
AUDIT = ROOT / 'tasks/outputs/reward-audit'
LEGACY_OUT = ROOT / 'tasks/outputs/expert-review-20261014'
TOOL_CALL = re.compile(r'(tools\.py\s+(inspect|number|design|sample|predict|reward|doctor)'
                       r'|generate\.py\b|\bboltzgen\b|\bbindcraft2?\b|\brfantibody\b'
                       r'|\bgerminal\b|\bigg?m\b|\bproteinmpnn\b|\bmber\b)', re.I)
INVOCATION = re.compile(r'tools\.py\s+(?:--\S+\s+)*(inspect|number|design|sample|predict|reward|doctor)'
                        r'|generate\.py\s+--tool\s+(\S+)', re.I)
MAX_CALLS = 20


def rows_and_metrics():
    """Audit cache: one row per scored candidate, one metric dict per (report, id)."""
    return common.load_rows(), common.load_metrics()


def sequence_of(record):
    return record.get('sequence') or ''


def candidate_index(report_path):
    """id -> {sequence, structure_file, generator} for one reward output directory.

    `request.json` sits next to the report in both output layouts and carries the
    submitted sequence and structure path; the invocation-based reader covers runs
    that shipped candidates as a separate file.
    """
    found = {}
    try:
        for candidate in json.loads((report_path.parent / 'request.json').read_text()).get('candidates') or []:
            found[str(candidate.get('id'))] = dict(candidate)
    except (OSError, ValueError, AttributeError):
        pass
    for identifier, candidate in common.candidate_metadata(report_path).items():
        found.setdefault(str(identifier), {}).update(candidate)
    # Older runs write the invocation one level up and ship candidates as a separate file.
    run = ROOT / 'runs' / report_path.relative_to(ROOT / 'runs').parts[0]
    for invocation in sorted(report_path.parent.glob('attempt-*/invocation.json')) + \
            sorted(report_path.parent.glob('invocation.json')):
        try:
            arguments = json.loads(invocation.read_text()).get('arguments') or {}
            name = arguments.get('candidates')
            if not name:
                continue
            for base in (run, report_path.parent):
                path = base / name
                if path.is_file():
                    for candidate in json.loads(path.read_text()):
                        found.setdefault(str(candidate.get('id')), {}).update(candidate)
                    break
        except (OSError, ValueError, TypeError):
            continue
    return found


def design_note(record, chain):
    """What produced the submitted structure, from the design step's own record if there is one."""
    directory = design_directory(record)
    if directory:
        try:
            result = json.loads((directory / 'result.json').read_text())
        except (OSError, ValueError):
            result = {}
        if result.get('method'):
            mutations = result.get('mutations') or []
            return '%s（%d 处突变；结构 `%s`）' % (
                result['method'], len(mutations), record.get('structure_file') or directory.name + '/design.pdb')
    for step in chain:
        if step['tool'] == 'design':
            return '`tools.py design`（输出 `%s`）' % step['output']
    if record.get('generator'):
        return '`%s`' % record['generator']
    return '生成式工具或 worker 自写脚本（磁盘上没有单独的生成步记录）'


def seed_of(site, seeds):
    """Seed binder sequence of the site's target, if the target defines one."""
    return seeds.get(target_of(site), '')


def target_of(site):
    """The `targets/` directory whose name is the longest match inside this site id."""
    candidates = [name for name in target_names() if name in (site or '')]
    return max(candidates, key=len, default='')


def target_names():
    return [path.parent.name for path in (ROOT / 'targets').glob('*/target.json')]


def differences(sequence, seed, cdr_positions):
    """Position-wise differences, tagged CDR or framework (IMGT numbering, 1-based)."""
    changes = []
    for index, (new, old) in enumerate(zip(sequence, seed), 1):
        if new != old:
            changes.append('%s%d%s%s' % (old, index, new,
                                         '（CDR）' if index in cdr_positions else ''))
    return changes


def cdr_positions(target):
    path = ROOT / 'targets' / target / 'target.json'
    try:
        return set(json.loads(path.read_text())['targets'][0].get('cdr_positions') or [])
    except (OSError, ValueError, KeyError, IndexError):
        return set()


def margin(value, op, threshold):
    """How far past the gate, as a fraction of the threshold; smaller is more fragile."""
    if value is None or isinstance(value, bool):
        return None
    if op in ('gt', 'ge'):
        return (value - threshold) / abs(threshold) if threshold else None
    return (threshold - value) / abs(threshold) if threshold else None


def session_calls(run, needles):
    """Tool calls from the run's raw rollout that mention this candidate, in time order."""
    found = []
    directory = ROOT / 'runs' / run / 'sessions'
    if not directory.is_dir():
        return found
    for path in sorted(directory.rglob('*.jsonl')):
        with path.open(errors='replace') as stream:
            for line in stream:
                if not any(needle in line for needle in needles):
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get('type') != 'response_item':
                    continue
                payload = event.get('payload') or {}
                kind = payload.get('type')
                if kind == 'function_call':
                    arguments = payload.get('arguments') or ''
                elif kind == 'custom_tool_call':
                    arguments = payload.get('input') or ''
                else:
                    continue
                if not any(needle in arguments for needle in needles):
                    continue
                command = arguments
                if kind == 'function_call':
                    try:
                        command = json.loads(arguments).get('cmd', arguments)
                    except ValueError:
                        command = arguments
                else:
                    match = re.search(r'cmd:\s*"((?:[^"\\]|\\.)*)"', arguments)
                    if match:
                        command = match.group(1)
                command = ' '.join(str(command).replace('\\n', ' ').split())
                found.append({'at': event.get('timestamp', ''),
                              'tool': TOOL_CALL.search(command).group(0) if TOOL_CALL.search(command) else
                                      (payload.get('name') or kind),
                              'command': command,
                              'session': path.name})
    return sorted(found, key=lambda item: item['at'])


DESIGN_STEPS = {}


def design_directory(record):
    """Directory of the `tools.py design` step that produced this candidate, if any.

    The submitted path may be relative to the run, to the worker, or to the report,
    so several bases are tried before one indexed scan per run.
    """
    run = ROOT / 'runs' / record['run']
    report = Path(ROOT / record['report'])
    structure = record.get('structure_file')
    if structure:
        parent = Path(str(structure)).parent
        for base in (run, report.parent, report.parent.parent, report.parent.parent.parent):
            if (base / parent / 'call.json').is_file():
                return base / parent
    key = record['run']
    if key not in DESIGN_STEPS:
        DESIGN_STEPS[key] = [path for path in run.glob('**/design-*')
                             if path.is_dir() and (path / 'call.json').is_file()] if run.is_dir() else []
    identifier = str(record['id'])
    matches = [path for path in DESIGN_STEPS[key] if identifier in path.name]
    return max(matches, key=lambda path: len(path.name)) if matches else None


PROVENANCE = {}


def provenance_of(record):
    """The run's own provenance record for this candidate, if the worker wrote one.

    Generative routes are scripted by the worker rather than by `tools.py`, so the only
    per-candidate record of what was generated is whatever the worker itself kept.
    """
    run = ROOT / 'runs' / record['run']
    if record['run'] not in PROVENANCE:
        PROVENANCE[record['run']] = sorted(run.glob('**/*provenance*.json')) if run.is_dir() else []
    for path in PROVENANCE[record['run']]:
        try:
            data = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            data = data.get('candidates') or data.get('provenance')
        if not isinstance(data, list):
            continue
        for item in data:
            if isinstance(item, dict) and str(item.get('id')) == str(record['id']):
                return path.relative_to(ROOT), item
    return None, None


def read_step(path):
    try:
        call = json.loads(path.read_text())
        invocation = json.loads((path.parent / 'invocation.json').read_text())
    except (OSError, ValueError):
        return None
    arguments = invocation.get('arguments') or {}
    return {'tool': call.get('tool'), 'status': call.get('status'),
            'started_at': call.get('started_at'), 'elapsed_seconds': call.get('elapsed_seconds'),
            'gpu': call.get('gpu'), 'output': arguments.get('output'),
            'candidates_file': arguments.get('candidates'),
            'attempt': path.parent.name}


def tool_chain(record):
    """Every recorded step behind this candidate, oldest first.

    The submitted structure's own directory holds the design step (when the design went
    through `tools.py`); the reward output directory holds the scoring step. Generators
    that dump structures through a worker script leave no step record, which the card says.
    """
    chain = []
    directory = design_directory(record)
    if directory:
        for path in sorted(directory.glob('call.json')) + sorted(directory.glob('attempt-*/call.json')):
            step = read_step(path)
            if step:
                chain.append(step)
    chain += step_records(Path(ROOT / record['report']))
    seen, ordered = set(), []
    for step in sorted(chain, key=lambda item: item['started_at'] or ''):
        key = (step['tool'], step['started_at'])
        if key in seen:
            continue
        seen.add(key)
        ordered.append(step)
    return ordered


def step_records(report):
    """The recorded reward invocation(s) behind this candidate's report.

    Newer runs keep one record per attempt under `attempt-NN/`; older ones write
    `call.json` straight into the output directory.
    """
    steps = []
    locations = sorted(report.parent.glob('attempt-*/call.json')) or [report.parent / 'call.json']
    for attempt in locations:
        try:
            call = json.loads(attempt.read_text())
            invocation = json.loads((attempt.parent / 'invocation.json').read_text())
        except (OSError, ValueError):
            continue
        arguments = invocation.get('arguments') or {}
        steps.append({
            'tool': call.get('tool'), 'status': call.get('status'),
            'started_at': call.get('started_at'), 'elapsed_seconds': call.get('elapsed_seconds'),
            'gpu': call.get('gpu'), 'output': arguments.get('output'),
            'candidates_file': arguments.get('candidates'),
            'attempt': attempt.parent.name})
    return steps


def value_of(checks, name):
    """metrics.json stores one plain value per rule; the reward report stores a dict."""
    entry = (checks or {}).get(name)
    return entry.get('value') if isinstance(entry, dict) else entry


def rule_table(checks, rules):
    lines = ['| 规则 | 实测 | 门槛 | 余量 |', '|---|---:|---:|---:|']
    fragile = []
    for rule in rules:
        name = rule['name']
        value = value_of(checks, name)
        ratio = margin(value, rule['op'], rule['threshold'])
        if ratio is not None:
            fragile.append((ratio, name))
        lines.append('| `%s` | %s | %s %s | %s |' % (
            name, '—' if value is None else (str(value).lower() if isinstance(value, bool) else value),
            rule['op'], rule['threshold'],
            '—' if ratio is None else '%+.1f%%' % (100 * ratio)))
    fragile.sort()
    return lines, [name for _, name in fragile[:3]]


def generated_by(record):
    """One line naming the route: the design step's own method, else the worker's record."""
    path, provenance = provenance_of(record)
    if provenance:
        source = provenance.get('source')
        arm = provenance.get('arm')
        generator = 'BoltzGen' if source and 'intermediate_designs' in str(source) else \
            (record.get('generator') or 'worker 自写脚本')
        return '%s，arm `%s`（来源 `%s`，详见下「生成记录」）' % (generator, arm, source)
    return design_note(record, tool_chain(record))


def card(record, checks, rules, seeds):
    sequence = sequence_of(record)
    seed = seed_of(record['site'], seeds)
    positions = cdr_positions(target_of(record['site']))
    lines = ['# %s / `%s`' % (record['site'], record['id']), '',
             '- **结论**：15/15 全部通过（run `%s`）' % record['run'],
             '- **这个抗体是怎么产生的**：%s' % generated_by(record),
             '- **与已知/seed binder 的关系**：%s' % (record.get('novelty') or 'unknown')
             + ('（相似度 %s）' % record['identity'] if record.get('identity') is not None else ''),
             '- **完整证据**：`%s`' % record['report']]
    if sequence:
        lines += ['', '## 序列', '', '```', sequence, '```']
        if seed and len(sequence) == len(seed):
            changes = differences(sequence, seed, positions)
            lines.append('- 与 seed 等长：%d 处不同%s' % (
                len(changes), ('：' + ', '.join(changes)) if changes else '（与 seed 完全一致）'))
        elif seed:
            ratio = SequenceMatcher(None, sequence, seed, autojunk=False).ratio()
            lines.append('- 与 seed 不等长（seed %d aa / 本条 %d aa，相似度 %.2f）'
                         % (len(seed), len(sequence), ratio))
    else:
        lines.append('- 序列未记录在 invocation 里（见 reward 报告）')
    lines += ['', '## 15 项指标 vs 门槛']
    table, fragile = rule_table(checks, rules)
    lines += table
    if fragile:
        lines.append('')
        lines.append('**最脆弱的三条**（余量最小）：%s' % ', '.join('`%s`' % name for name in fragile))
    path, provenance = provenance_of(record)
    if provenance:
        detail = []
        for key in ('arm', 'window', 'source', 'mutations', 'substitutions', 'pdb_sha256'):
            if provenance.get(key) not in (None, '', []):
                value = provenance[key]
                detail.append('%s = `%s`' % (key, ', '.join(map(str, value)) if isinstance(value, list) else value))
        lines += ['', '## 生成记录（worker 自己留的来源文件）', '',
                  '`%s`：%s' % (path, '；'.join(detail))]
    lines += ['', '## 这个抗体对应的工具调用', '',
              '工具调度器为每一步写了 `call.json`，下面是本候选的实际调用链（按时间）：', '']
    chain = tool_chain(record)

    if chain:
        lines += ['| 工具 | 状态 | 开始 | 耗时(s) | GPU | 输出目录 | 输入候选文件 |', '|---|---|---|---|---|---|---|']
        for step in chain:
            lines.append('| `%s` | %s | %s | %s | %s | `%s` | `%s` |' % (
                step['tool'], step['status'], (step['started_at'] or '')[:19],
                step['elapsed_seconds'], step['gpu'], step['output'], step['candidates_file']))
    else:
        lines.append('（没有找到与本候选相关的 step 记录）')
    calls = [call for call in session_calls(record['run'], [record['id']])
             if INVOCATION.search(call['command'])]
    if calls:
        lines += ['', 'worker 会话里直接跑过的工具命令：', '',
                  '| 时间 | 工具 | 命令（截断） |', '|---|---|---|']
        for call in calls[:MAX_CALLS]:
            lines.append('| %s | `%s` | `%s` |' % (call['at'][:19], call['tool'],
                                                   call['command'][:160].replace('|', '\\|')))
    elif not chain:
        lines.append('')
        lines.append('生成这一步没有在磁盘上单独留痕（worker 用自写脚本直接产出结构），'
                     '因此给不出可核查的逐条调用；该靶点的路线叙述见 `workflows/`。')
    lines += ['', '## 边界', '',
              '这 15 项是结构筛选协议，不是实验结合/亲和力/功能测量。通过只说明结构筛选达标。']
    return '\n'.join(lines) + '\n', fragile


def score(checks, rules):
    """Min relative margin over all rules: the candidate's own closest-to-failing gate."""
    ratios = [margin(value_of(checks, rule['name']), rule['op'], rule['threshold'])
              for rule in rules if not isinstance(value_of(checks, rule['name']), bool)]
    ratios = [ratio for ratio in ratios if ratio is not None]
    return min(ratios) if ratios else 0.0


def worker_of(row):
    parts = row['report'].split('/')
    return parts[3] if len(parts) > 3 else '?'


def select(rows, metrics, rules, limit):
    """Cards spread across antigens, not concentrated on the two that produced the most.

    Every site gets an equal share. Within a site the pick is the strongest pass, the
    weakest pass (so the expert sees that site's fragile end), then one from each route.
    """
    by_site = {}
    for row in rows:
        by_site.setdefault(row['site'], []).append(row)
    per_site = max(2, limit // max(len(by_site), 1))
    chosen, picked_by_site = [], {}
    for site in sorted(by_site, key=lambda name: (-len(by_site[name]), name)):
        ranked = sorted(by_site[site],
                        key=lambda row: -score(metrics.get((row['report'], str(row['id']))), rules))
        picked, seen = [], set()

        def take(row):
            key = (row['report'], row['id'])
            if key not in seen:
                seen.add(key)
                picked.append(row)

        take(ranked[0])
        take(ranked[-1])
        routes = {}
        for row in ranked:
            routes.setdefault(worker_of(row), []).append(row)
        order = sorted(routes, key=lambda name: -len(routes[name]))
        index = 0
        while len(picked) < per_site and index < 100:
            route = order[index % len(order)]
            if routes[route]:
                take(routes[route].pop(0))
            index += 1
        chosen.extend(picked)
        picked_by_site[site] = (picked, seen)
    # Spend any leftover budget on the sites that produced the most, so a reviewer who
    # asks for "more of the big ones" gets them without unbalancing the first round.
    for site in sorted(by_site, key=lambda name: (-len(by_site[name]), name)):
        if len(chosen) >= limit:
            break
        picked, seen = picked_by_site[site]
        ranked = sorted(by_site[site],
                        key=lambda row: -score(metrics.get((row['report'], str(row['id']))), rules))
        for row in ranked:
            if len(chosen) >= limit or len(picked_by_site[site][0]) >= per_site + 3:
                break
            key = (row['report'], row['id'])
            if key in seen:
                continue
            seen.add(key)
            picked.append(row)
            chosen.append(row)
    return chosen


def parse_labels(args, parser):
    """Exact-match label filter, deduplicated in the order given; None means no filter."""
    if not args.labels:
        return None
    labels = []
    for label in args.labels.split(','):
        label = label.strip()
        if label and label not in labels:
            labels.append(label)
    if not labels:
        parser.error('--labels 解析后为空')
    return labels


def label_slug(labels):
    """Filesystem-safe suffix for the filtered default output directory."""
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', '-'.join(labels).lower())).strip('-')


def output_directory(args, parser, labels):
    """Where this run writes. The archived 2026-10-14 package is only rebuilt on explicit request."""
    date = args.date or time.strftime('%Y%m%d', time.gmtime())
    if not re.fullmatch(r'\d{8}', date):
        parser.error('--date 必须是 YYYYMMDD，收到 %r' % date)
    name = 'expert-review-%s' % date
    if labels:
        name += '-' + label_slug(labels)
    out = Path(args.output) if args.output else ROOT / 'tasks/outputs' / name
    if not out.is_absolute():
        out = ROOT / out
    if out.resolve() == LEGACY_OUT.resolve() and not (args.date or args.output):
        parser.error('默认输出不会覆盖已归档的 %s；确要重建请显式给 --date 20261014 或 --output' % LEGACY_OUT)
    return date, out


def scope_note(labels):
    """One line stating the label restriction, for package docs; empty when unfiltered."""
    if not labels:
        return ''
    return '**范围：仅 `label` 为 %s 的候选**（`candidates.tsv` 精确匹配）；全库口径见 `tasks/outputs/reward-audit/`。' % (
        '、'.join('`%s`' % label for label in labels))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cards', type=int, default=60)
    parser.add_argument('--date', metavar='YYYYMMDD',
                        help='包日期戳（默认：今天，UTC）；决定默认输出目录与文档里的日期')
    parser.add_argument('--output', metavar='PATH',
                        help='输出目录（默认：tasks/outputs/expert-review-<date>[-<labels>]）')
    parser.add_argument('--labels', metavar='LABEL[,LABEL...]',
                        help='只收 candidates.tsv 里 label 精确匹配这些值的候选（作用于包内除 controls/ 外的所有内容）')
    args = parser.parse_args()
    labels = parse_labels(args, parser)
    date, out = output_directory(args, parser, labels)
    rules = common.reward_rules()
    rows, metrics = rows_and_metrics()
    for row in rows:
        row['rules_passed'] = int(row['rules_passed'])
        row['rules_total'] = int(row['rules_total'])
    if labels:
        rows = [row for row in rows if row['label'] in labels]
        if not rows:
            parser.error('--labels %s 在 candidates.tsv 里没有匹配任何候选，不生成空包' % ','.join(labels))
    seeds = common.seed_sequences()
    passing = [row for row in rows if row['rules_passed'] == 15]

    if out.exists():
        shutil.rmtree(out)
    (out / 'candidates').mkdir(parents=True)
    (out / 'prompts').mkdir()
    (out / 'workflows').mkdir()
    (out / 'controls').mkdir()

    for prompt in sorted((ROOT / 'prompts').glob('*.md')):
        shutil.copy2(prompt, out / 'prompts' / prompt.name)

    details = {}
    for row in passing:
        report = ROOT / row['report']
        metadata = candidate_index(report)
        record = dict(row)
        record.update(metadata.get(row['id']) or {})
        record['novelty'], record['substitutions'], record['identity'] = common.classify(
            record.get('sequence') or '', seed_of(row['site'], seeds))
        details[(row['report'], row['id'])] = (record, (metrics.get((row['report'], str(row['id']))) or {}))

    # results.tsv: every pass, so nothing is hidden behind a curated subset.
    header = ['site', 'id', 'run', 'worker', 'generator', 'identity_to_seed', 'sequence',
              'closest_gate'] + [rule['name'] for rule in rules]
    lines = ['\t'.join(header)]
    for row in passing:
        record, checks = details[(row['report'], row['id'])]
        margins = [(margin(value_of(checks, rule['name']), rule['op'], rule['threshold']), rule['name'])
                   for rule in rules]
        margins = sorted(item for item in margins if item[0] is not None)
        lines.append('\t'.join(str(item) for item in [
            row['site'], row['id'], row['run'], row['report'].split('/')[3], record.get('generator'),
            record.get('identity'), record.get('sequence'), margins[0][1] if margins else ''] +
            [value_of(checks, rule['name']) for rule in rules]))
    (out / 'results.tsv').write_text('\n'.join(lines) + '\n')

    for index, row in enumerate(select(passing, metrics, rules, args.cards), 1):
        record, checks = details[(row['report'], row['id'])]
        text, _ = card(record, checks, rules, seeds)
        name = '%02d-%s-%s.md' % (index, row['site'], re.sub(r'\W+', '-', str(row['id'])))
        (out / 'candidates' / name).write_text(text)

    # prompts: one hash table so a reviewer can tie a run's behaviour to the text it ran under.
    hashes = {}
    for row in passing:
        try:
            record = json.loads((ROOT / 'runs' / row['run'] / 'run.json').read_text())
        except (OSError, ValueError):
            continue
        for name, digest in (record.get('prompt_sha256') or {}).items():
            hashes.setdefault(name, set()).add((digest, row['run']))
    prompt_lines = ['# 提示词版本', '',
                    '专家在读候选卡片时，如果需要知道 agent 当时被要求做什么，看 `prompts/` 下的原文；',
                    '下表是每个 run 记录下来的提示词哈希，用来确认卡片对应的确实是这些文本。', '',
                    '| 提示词 | 使用的哈希 | run 数 |', '|---|---|---|']
    for name in sorted(hashes):
        entries = hashes[name]
        for digest, _ in sorted(entries)[:6]:
            prompt_lines.append('| `%s` | `%s…` | %d |' % (name, digest[:16], len(entries)))
    (out / 'prompts' / 'index.md').write_text('\n'.join(prompt_lines) + '\n')

    write_pass_rates(rows, labels, out)
    write_tool_chains(passing, details, out)
    write_near_miss(rows, metrics, rules, out)
    write_controls(out)
    write_workflows(passing, out)
    write_attribution(passing, labels, date, out)
    write_readme(passing, rules, details, rows, metrics, labels, date, out)
    print('passing rows: %d; cards: %d; output: %s' % (
        len(passing), len(list((out / 'candidates').glob('*.md'))), out))


def write_pass_rates(rows, labels, out):
    """Overall and per-site pass rates, straight from the audit cache (candidates.tsv).

    Same denominator as `reward_audit.py`: every scored candidate in the cache is evaluated;
    a pass is `rules_passed == 15` (identical to `status == 'pass'` on the current cache).
    With `--labels` the rows are already restricted, and the header says so.
    """
    total = len(rows)
    passed = sum(1 for row in rows if row['rules_passed'] == 15)
    near = sum(1 for row in rows if row['rules_passed'] == 14)
    sites = {}
    for row in rows:
        entry = sites.setdefault(row['site'] or '?', {'n': 0, 'pass': 0, 'best': 0})
        entry['n'] += 1
        entry['pass'] += row['rules_passed'] == 15
        entry['best'] = max(entry['best'], row['rules_passed'])
    lines = [
        '# 通过率总览%s' % (('（label：%s）' % '、'.join(labels)) if labels else ''), '']
    if labels:
        lines += [scope_note(labels), '']
    lines += [
        '口径与 `tasks/outputs/reward-audit/candidates.tsv`（`tasks/tools/reward_audit.py` 的缓存）一致：',
        ('「已评分」是上述范围内的每一行候选' if labels else '「已评分」是缓存里的每一行候选')
        + '，「通过」是 `rules_passed == 15`。', '',
        '## 总体', '',
        '| 已评分候选 | 15/15 通过 | 通过率 | 14/15 近通过 |', '|---:|---:|---:|---:|',
        '| %d | %d | %.1f%% | %d |' % (total, passed, 100 * passed / max(total, 1), near), '',
        '## 逐 site', '',
        '| site | evaluated | pass | pass_rate | best rules_passed |', '|---|---:|---:|---:|---:|']
    for site, entry in sorted(sites.items(), key=lambda item: (-item[1]['pass'], -item[1]['best'], item[0])):
        lines.append('| `%s` | %d | %d | %.1f%% | %d/15 |' % (
            site, entry['n'], entry['pass'], 100 * entry['pass'] / max(entry['n'], 1), entry['best']))
    lines += ['',
              '> **边界**：15/15 是**结构筛选**（fresh AF3 + Rosetta 的 15 条规则，',
              '> 冻结合约见 `src/biology/reward.json`），不是实验结合/亲和力/功能证据。',
              '> 通过只说明结构与置信度达标，是否值得湿实验需要专家判断。', '']
    (out / 'pass-rates.md').write_text('\n'.join(lines) + '\n')


def write_scoped_audit(rows, metrics, labels, out):
    """A `reward_audit.py`-shaped report over the label-filtered rows only.

    Reuses the audit's own section builders so the numbers cannot drift from the full-corpus
    report's methodology; the header states the restriction so the file cannot be mistaken
    for the global `reward-audit-<date>.md`.
    """
    misses, total_misses = reward_audit.near_misses(rows)
    body = [
        '# Reward 审计（范围：label = %s）' % '、'.join('`%s`' % label for label in labels), '',
        scope_note(labels),
        '- 已评分候选 **%d** 条，`status=pass` **%d** 条，13/15 及以上 **%d** 条。'
        % (len(rows), sum(1 for row in rows if row['status'] == 'pass'), total_misses),
        '- 口径与 `tasks/tools/reward_audit.py` 完全一致（直接复用其 audit/single_failure/'
        'site_table/near_misses）；指标取自各 run 的 `reward-report.json`，缺失指标不算通过。',
        '- 只读审计：不改阈值、不跑预测。', '',
        '## 逐条规则', '']
    body += reward_audit.audit(rows, metrics)
    body += ['', '## 只差一条规则的近通过', '',
             '这些候选 15 项里只错 1 条，是最值得先看的；最后一列是"阈值放宽到这些候选的中位数"时的通过数。',
             '']
    body += reward_audit.single_failure(rows, metrics)
    body += ['', '## 按 site', '']
    body += reward_audit.site_table(rows)
    body += ['', '## 近通过榜（≥13/15，范围内）', '']
    body += misses
    (out / 'reward-audit.md').write_text('\n'.join(body) + '\n')


def write_tool_chains(passing, details, out):
    """One row per passing candidate: who made it and which steps are on record.

    This is the full-coverage index behind `tool-attribution.md` and the sampled cards in
    `candidates/`. Attribution comes from `tool_attribution.attribute()`; the design/reward
    step fields come from the step records on disk via `tool_chain()`. Where the generation
    step left no record, the field says so instead of guessing a route.
    """
    header = ['site', 'id', 'run', 'worker', 'generator', 'attributed_tool', 'attribution_evidence',
              'design_step_output', 'reward_report', 'reward_attempts']
    lines = ['\t'.join(header)]
    for row, attribution in zip(passing, tool_attribution.attribute(passing)):
        record, _ = details[(row['report'], row['id'])]
        chain = tool_chain(record)
        design = next((step for step in chain if step['tool'] == 'design'), None)
        rewards = [step for step in chain if step['tool'] == 'reward']
        design_output = (design or {}).get('output') or '（无生成步记录）'
        attempts = ','.join(step['attempt'] for step in rewards) or '（无 reward 步记录）'
        lines.append('\t'.join(str(item) for item in [
            row['site'], row['id'], row['run'], attribution['worker'],
            attribution['generator'] or record.get('generator') or '',
            attribution['tool'], attribution['how'], design_output, row['report'], attempts]))
    (out / 'tool-chains.tsv').write_text('\n'.join(lines) + '\n')


def write_near_miss(rows, metrics, rules, out):
    """What the gate excluded at 14/15, and which single rule did it.

    A reviewer needs the near misses as much as the passes: if the reward is separating
    on something arbitrary, this table is where it shows.
    """
    near = [row for row in rows if int(row['rules_passed']) == 14]
    lines = ['# 14/15 的近通过候选（被拦在门外的那一批）', '',
             '这些候选只差**一条**规则。如果它们和上面通过的候选在生物学上没什么差别，',
             '那说明这条规则在挑的不是你关心的东西。', '',
             '| site | id | 未过规则 | 实测 | 门槛 | run |', '|---|---|---|---|---|---|']
    by_rule = {}
    for row in sorted(near, key=lambda item: (item['site'] or '', str(item['id']))):
        rule = (row['failed_rules'] or '').split(',')[0]
        by_rule[rule] = by_rule.get(rule, 0) + 1
        value = value_of(metrics.get((row['report'], str(row['id']))), rule)
        spec = next((item for item in rules if item['name'] == rule), {})
        lines.append('| `%s` | `%s` | `%s` | %s | %s %s | `%s` |' % (
            row['site'], row['id'], rule, value, spec.get('op'), spec.get('threshold'), row['run']))
    lines += ['', '按未过规则统计：%s。' % ('、'.join('`%s` %d 条' % (name, count)
                                            for name, count in sorted(by_rule.items(), key=lambda x: -x[1]))
                                        or '—'),
              '', '（明细同样在 `results.tsv` 里没有收录——这份文件只列 14/15；要全量请看审计报告'
              '`tasks/outputs/reward-audit/reward-audit-<日期>.md`。）']
    (out / 'near-miss.md').write_text('\n'.join(lines) + '\n')


def write_controls(out):
    """The same 15 rules applied to the panel's own experimental/published binders."""
    lines = control_check.document()
    lines[0] = '# 对照：同一套 15 项规则用在真实/已发表抗体上'
    lines.insert(2, '（生成脚本：`tasks/tools/control_check.py`；下面每个靶点取与 seed 差异最小的可用参考。）')
    (out / 'controls' / 'README.md').write_text('\n'.join(lines) + '\n')


def write_workflows(passing, out):
    """One route narrative per producing worker, quoted verbatim from the run itself."""
    index = ['# 路线说明（原文摘自各 worker 自己的 result.md / summary.md）', '',
             '卡片里给的是"这一步调了什么工具"；这里给的是当时 agent 自己写的路线叙述，',
             '用于理解为什么会有这条路。文字未经改写。', '']
    copied = set()
    for row in passing:
        parts = row['report'].split('/')
        if len(parts) < 4:
            continue
        run, worker = parts[1], parts[3]
        for name in ('result.md',):
            path = ROOT / 'runs' / run / 'workers' / worker / name
            if path.is_file() and (run, worker, name) not in copied:
                copied.add((run, worker, name))
                target = out / 'workflows' / ('%s-%s-%s' % (run, worker, name))
                shutil.copy2(path, target)
                index.append('- [`%s`](%s) — %s / %s' % (target.name, target.name, run, worker))
        summary = ROOT / 'runs' / run / 'summary.md'
        if summary.is_file() and (run, 'summary.md') not in copied:
            copied.add((run, 'summary.md'))
            target = out / 'workflows' / ('%s-summary.md' % run)
            shutil.copy2(summary, target)
            index.append('- [`%s`](%s) — run 级总结' % (target.name, target.name))
    (out / 'workflows' / 'index.md').write_text('\n'.join(index) + '\n')


def write_attribution(passing, labels, date, out):
    """Which tool actually produced each passing antibody, and whether the new ones got used at all.

    The expert's question is "do the added tools help", and a worker directory name is not an
    answer: a worker called `gen-iggm-rfab` can run a non-generative fallback lane and a worker
    called `gen-boltzgen` can ship BoltzGen backbones with sequence-only mutations on top. So the
    per-candidate verdict comes from `tool_attribution.py`, which reads the `generator` field the
    worker itself wrote, then the generation-step provenance, and only falls back to names.
    """
    attributed = tool_attribution.attribute(passing)
    since = [item for item in attributed if item['run'] >= '20261009']
    counts, strong = {}, {}
    for item in attributed:
        counts[item['tool']] = counts.get(item['tool'], 0) + 1
        if '弱' not in item['how']:
            strong[item['tool']] = strong.get(item['tool'], 0) + 1
    lines = [
        '# 这些抗体分别出自哪个工具', '']
    if labels:
        lines += [scope_note(labels), '']
    lines += [
        '数据来源 `tasks/tools/tool_attribution.py`（随本包一起重新生成）。判定顺序：',
        'worker 自己写在候选文件里的 `generator` 字段 → 生成步的 provenance 记录 → 候选批次文件名 →',
        'worker 目录名。**只有前两种算一手证据**，靠目录名判出来的在表里单独标出，请打折看。', '',
        '## 全部 %d 条通过候选' % len(attributed), '',
        '| 工具 | 通过条数 | 有一手证据 |', '|---|---:|---:|']
    for name, number in sorted(counts.items(), key=lambda kv: -kv[1]):
        lines.append('| %s | %d | %d |' % (name, number, strong.get(name, 0)))
    lines += ['', '## 只看生成式工具到位之后（run 日期 ≥ 2026-10-09）：%d 条' % len(since), '',
              '| 工具 | 通过条数 |', '|---|---:|']
    for name, number in sorted(collections.Counter(item['tool'] for item in since).items(),
                               key=lambda kv: -kv[1]):
        lines.append('| %s | %d |' % (name, number))
    if counts.get('未标注'):
        by_run = collections.Counter(item['run'] for item in attributed if item['tool'] == '未标注')
        lines += ['', '「未标注」的 %d 条按 run 拆开：' % counts['未标注'], '',
                  '| run | 条数 |', '|---|---:|']
        for run, number in by_run.most_common(5):
            lines.append('| `%s` | %d |' % (run, number))
        early = sorted(run for run in by_run if run < tool_attribution.GENERATIVE_FROM)
        if early:
            lines += ['', '其中 %s 等 run 早于生成式工具到位（%s 及更早），按构造只可能用内置序列优化栈；'
                      '其余是 worker 名里不带路线信息的 run。都没有一手记录留痕，所以不替它们下结论。' % (
                          '、'.join('`%s`' % run for run in early[:3]),
                          '%s-%s-%s' % (tool_attribution.GENERATIVE_FROM[:4],
                                        tool_attribution.GENERATIVE_FROM[4:6],
                                        tool_attribution.GENERATIVE_FROM[6:])), '']
        else:
            lines += ['', '这些 run 都在生成式工具到位之后，但候选文件的 `generator` 字段、生成步 provenance、',
                      '候选批次文件名和 worker 目录名里都没有留下一手工具记录，所以不替它们下结论；',
                      '逐条的归据证据等级见 `tool-chains.tsv`。', '']
    generative = {name: counts.get(name, 0) for name, _ in tool_attribution.PATTERNS if counts.get(name)}
    gen_total = sum(generative.values())
    if gen_total and generative.get('boltzgen', 0) * 2 > gen_total:
        gen_line = '在可归因到生成式工具的 %d 条候选里，BoltzGen 占大头（%d 条）' % (
            gen_total, generative['boltzgen'])
    elif gen_total:
        gen_top, gen_top_n = max(generative.items(), key=lambda kv: kv[1])
        gen_line = '可归因到生成式工具的候选共 %d 条，最多的是 %s（%d 条，未过半）' % (gen_total, gen_top, gen_top_n)
    else:
        gen_line = '本范围内没有可归因到生成式工具的通过候选'
    ranked = sorted(((name, number) for name, number in counts.items() if name != '未标注'),
                    key=lambda kv: -kv[1])
    top_name, top_number = ranked[0] if ranked else ('（无可归因候选）', 0)
    lines += [
        '', '## 但要小心：worker 目录名不等于产出工具', '',
        '（以下两条是 2026-10-13 全库排查时的历史示例，用来说明目录名≠产出工具；不一定属于本包范围。）', '',
        '- `20261013-arc-nl-vhh-panel10-002` 里有个 worker 叫 `gen-iggm-rfab`，产出了 31 条通过——',
        '  但逐条查它的候选文件，那批是**非生成式的兜底 lane**（MPNN + repack），IgGM 的名字底下没有 IgGM 的产物。',
        '- `20261013-cep164-ntd-vhh-night-n006-001` 里 27 条通过候选（`m19n2`、`m09n2`、`ds_an*` 等）在候选文件里',
        '  查不到出处，但它们自己的 `result.md` 写明是"以 BoltzGen 设计骨架为起点"做界面疏水化 + repack，',
        '  所以算 BoltzGen 的产出——**是 BoltzGen 定了骨架和姿态，后面的工具只改序列**。',
        '',
        '## 和之前两版的对比', '',
        '| 给专家的版本 | 通过候选 | 生成式工具产出 |', '|---|---|---|',
        '| `workflow_review`（10-11） | 41 | **0**（全部 ProteinMPNN + PyRosetta） |',
        '| `gentools-review-20261011`（10-11，专家建议后加工具的第一版） | 0 | 326 条生成式候选，**0 条全过**，12 条 14/15 |',
        '| 本包（%s） | %d | 生成式时代 %d 条；%s |' % (
            '%s-%s' % (date[4:6], date[6:]), len(attributed), len(since), gen_line),
        '',
        '结论：本范围内通过最多的是 **%s**（%d/%d 条）；%s。' % (
            top_name, top_number, len(attributed), gen_line),
        '逐条证据见 `tool-chains.tsv` 与 `candidates/` 每张卡片的工具调用链。', '',
    ]
    (out / 'tool-attribution.md').write_text('\n'.join(lines) + '\n')


def write_readme(passing, rules, details, rows, metrics, labels, date, out):
    fragile = []
    for row in passing:
        checks = details[(row['report'], row['id'])][1]
        for rule in rules:
            ratio = margin(value_of(checks, rule['name']), rule['op'], rule['threshold'])
            if ratio is not None:
                fragile.append((ratio, row, rule['name']))
    fragile.sort(key=lambda item: item[0])
    near_line = [item for item in fragile if item[0] < 0.01]
    by_rule = {}
    for ratio, row, rule in near_line:
        by_rule[rule] = by_rule.get(rule, 0) + 1
    # Filtered packages get a scoped audit built from the same section builders as
    # `reward_audit.py`; unfiltered packages embed the latest full-corpus audit verbatim.
    if labels:
        write_scoped_audit(rows, metrics, labels, out)
        audit_note = '（本包**仅含范围内的统计**，由 `reward_audit.py` 的同一套函数对过滤后候选生成，勿当全库报告。）'
    else:
        audits = sorted(AUDIT.glob('reward-audit-*.md'))
        audit_note = '（生成时未找到 `tasks/outputs/reward-audit/reward-audit-*.md`，本包未附。）'
        if audits:
            shutil.copy2(audits[-1], out / 'reward-audit.md')
            audit_note = '（全库报告，原文 `%s`，生成日期 %s。）' % (
                audits[-1].relative_to(ROOT), audits[-1].name[len('reward-audit-'):-len('.md')])
    human_date = '%s-%s-%s' % (date[:4], date[4:6], date[6:])
    site_counts = collections.Counter(row['site'] for row in passing)
    top_sites = site_counts.most_common(2)
    top_text = '、'.join('`%s` %d 条' % (site, count) for site, count in top_sites)
    top_total = sum(count for _, count in top_sites)
    try:
        shown_out = str(out.relative_to(ROOT))
    except ValueError:
        shown_out = str(out)
    repro = 'python3 tasks/tools/expert_review.py --date %s' % date
    if labels:
        repro += ' --labels %s' % ','.join(labels)
    lines = [
        '# 给生物专家的复核包（%s）%s' % (human_date, (' — label：%s' % '、'.join(labels)) if labels else ''), '']
    if labels:
        lines += [scope_note(labels), '']
    lines += [
        '这批候选全部通过了同一套 15 项结构筛选（`src/biology/reward.json`，冻结合约）。',
        '我们希望请你判断的是：**这些候选里哪些值得进入湿实验，哪些只是"结构上好看"**。', '',
        '## 包里有什么', '',
        f'- `results.tsv`：**全部 {len(passing)} 条** 15/15 候选，一条一行，含序列、15 项实测值、',
        '  与 seed binder 的相似度、以及它离失败最近的那条规则。没有被精选藏起来的部分。',
        '- `pass-rates.md`：总体与逐 site 的通过率（已评分 %d 条、15/15 %d 条、14/15 近通过），'
        '口径与 reward 审计缓存 `candidates.tsv` 一致。' % (len(rows), len(passing)),
        '- `reward-audit.md`：reward 审计报告%s' % audit_note,
        '- `near-miss.md`：**14/15 的近通过**——只差一条规则被拦下的那批，按未过规则分组。',
        '- `tool-chains.tsv`：**全部通过候选**的工具链索引（一条一行）：归因工具与证据等级、',
        '  生成步输出、reward 报告与尝试次数。这是全量索引；`candidates/` 里的卡片是抽样详细页，',
        '  两者可以互查。',
        '- `candidates/`：抽样 %d 条、逐条一页卡片。每页有序列、15 项实测值 vs 门槛（标出最脆弱的三条）、'
        % min(len(passing), len(list((out / 'candidates').glob('*.md')))),
        '  **这个抗体对应的工具调用**、以及 reward 调用记录和证据路径。',
        '- `controls/`：同一个筛选用在**真实实验/已发表抗体**上的结果，用来判断这把尺子本身准不准。',
        '- `prompts/`：我们给 agent 的提示词原文（主智能体 + 子智能体），以及每个 run 记录的哈希。',
        '- `workflows/`：**每个靶点一条路线说明**，原文摘自当时子智能体的 result.md。',
        '- `tool-attribution.md`：这些抗体分别出自哪个工具，以及新增的工具到底有没有派上用场。',
        '- 旧的 `workflow_review/` 已移入 `tasks/archive/workflow_review-20261011/`，由本包取代。', '',
        '## 请专家优先回答的三个问题', '',
        '1. **这些序列像不像能结合的纳米抗体？** 重点看 CDR3 的长度/成环、是否有非典型的半胱氨酸、',
        '   框架是否保持 VHH 的典型特征。',
        '2. **"离失败最近的规则"那一列，是不是正好落在你最不放心的候选上？** 我们把它列出来，',
        '   就是想请你用经验判断这 15 项是不是在度量你关心的东西。',
        '3. **`interface_hydrophobicity`（阈值 ≥45）** 这条是否合理：真实晶体对照只有 45.45，',
        '   面板里几个已发表纳米抗体反而不过（`controls/` 里有表）。这条要不要改、怎么改，',
        '   我们不会自己动，等你定。', '',
        '## 先说清边界', '',
        '- 这是**结构筛选协议**，不是实验结合/亲和力/功能测量。通过只代表结构与置信度达标。',
        '- 通过候选仍高度集中：最多的两个 site 是 %s，合计 %d/%d 条；'
        '本包共有 %d 个 site 出现过 15/15。' % (top_text, top_total, len(passing), len(site_counts)),
        '- 多数通过候选与 seed binder 骨架高度相似（CDR 级重设计），不是全新的骨架；',
        '  `results.tsv` 的 `identity_to_seed` 一列是逐条的实测相似度。', '',
        '## 复核方式', '',
        '```bash',
        '%s   # 重新生成整个包（只读 runs/）' % repro,
        '# 输出到 %s；换目录用 --output PATH' % shown_out,
        '```', '',
        '## 贴线通过的情况（这是最需要专家看的一节）', '',
        '在 %d 条通过候选里，有 **%d 条（%.0f%%）是贴着阈值过的**（余量 < 1%%，也就是恰好压在门槛上）。'
        % (len(passing), len(near_line), 100 * len(near_line) / max(len(passing), 1)),
        '按规则分布：%s。' % ('、'.join('`%s` %d 条' % (name, count)
                                     for name, count in sorted(by_rule.items(), key=lambda x: -x[1])) or '—'),
        '', '下面列 12 条例子。**如果这些恰恰是你最不放心的候选，那说明这 15 项确实在度量你关心的东西；'
        '如果不是，请告诉我们缺了什么。**', '',
        '| site | id | 贴的是哪条 | 实测 | 门槛 |', '|---|---|---|---|---|']
    for ratio, row, rule in fragile[:12]:
        value = value_of(details[(row['report'], row['id'])][1], rule)
        threshold = next((item for item in rules if item['name'] == rule), {})
        lines.append('| `%s` | `%s` | `%s` | %s | %s %s |' % (
            row['site'], row['id'], rule, value,
            threshold.get('op'), threshold.get('threshold')))
    (out / 'README.md').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
