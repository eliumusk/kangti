"""Read-only scientific and execution accounting for a cold/warm model series.

Round scores are incremental, deadline-limited, and deduplicated by sequence.
GPU utilization uses timestamp-weighted samples with missing intervals reported.
Transcript script categories are explicit heuristics, not semantic quality scores.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab import Lab
from lab.diversity import effective_sequences
from lab.domain import CandidateSet
from kernel.utils import read_json, write_json


def timestamp(value):
    return datetime.fromisoformat(value).timestamp()


def eval_counts(evaluations, candidates, seed_sequence, previous=()):
    complete = [e for e in evaluations if e.verdict in {'pass', 'fail'}]
    measured = {candidates[e.candidate_id].sequence for e in complete}
    passed = {candidates[e.candidate_id].sequence for e in complete if e.verdict == 'pass'}
    previous_measured = {candidates[e.candidate_id].sequence for e in previous if e.verdict in {'pass', 'fail'}}
    previous_passed = {candidates[e.candidate_id].sequence for e in previous if e.verdict == 'pass'}
    sequence_counts = Counter(candidates[e.candidate_id].sequence for e in complete)
    new_sequences = measured - previous_measured
    return {
        'evaluation_records': len(evaluations), 'verdict_counts': dict(Counter(e.verdict for e in evaluations)),
        'unique_evaluated': len(measured), 'unique_pass': len(passed),
        'pass_rate': len(passed) / len(measured) if measured else None,
        'excluding_seed': {'unique_evaluated': len(measured - {seed_sequence}),
                           'unique_pass': len(passed - {seed_sequence}),
                           'pass_rate': len(passed - {seed_sequence}) / len(measured - {seed_sequence}) if measured - {seed_sequence} else None},
        'newly_evaluated_sequences': len(new_sequences), 'newly_evaluated_pass': len(passed & new_sequences),
        'additional_unique_pass': len(passed - previous_passed),
        'effective_pass_sequences': effective_sequences(passed),
        'repeated_sequence_evaluations': sum(n-1 for n in sequence_counts.values()),
        'failed_rules': dict(Counter(rule for e in complete for rule in e.failed_rules)),
        'definition': 'any pass for a sequence within the window; repeated poses do not enlarge denominator',
    }


def command_category(command):
    """Conservative, reproducible labels. Raw counts do not prove saved effort."""
    if re.search(r'\b(python\d*|awk|jq)\b', command):
        if re.search(r'(mutat|cdr|residue|Bio\.PDB|numpy|distance|sequence_changes|glycos)', command, re.I):
            return 'scientific_or_mixed_script'
        if re.search(r'(json\.load|json\.loads|json\.dump|sys\.stdin|glob\(|rglob\(|read_csv|DictReader|\.pdb|\.json)', command):
            return 'data_handling_script'
        return 'other_script'
    if re.search(r'(\bls\b|\bfind\b|\btail\b|\bgrep\b).*artifacts', command):
        return 'artifact_navigation'
    return 'ordinary_command'


def session_events(path):
    if path.suffix == '.zstd':
        process = subprocess.Popen(['zstd','-q','-d','-c',str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        stream = process.stdout
    else:
        process = None
        stream = path.open()
    try:
        for line in stream:
            try: yield json.loads(line)
            except ValueError: continue  # a live final frame may not be flushed yet
    finally:
        stream.close()
        if process: process.wait()


def transcript(paths, start=None, end=None):
    calls, categories, failures = Counter(), Counter(), 0
    first = last = None
    commands = []
    for path in paths:
        for event in session_events(path):
            event_ms = event.get('time')
            if event_ms is not None and ((start is not None and event_ms < start * 1000) or
                                         (end is not None and event_ms > end * 1000)):
                continue
            data=event.get('data',{})
            if event.get('type') == 'tool/call':
                name=data['name'];calls[name]+=1
                value=data.get('arguments',{})
                try: value=json.loads(value) if isinstance(value,str) else value
                except ValueError: value={}
                if name == 'bash' and isinstance(value,dict):
                    command=value.get('command','');category=command_category(command)
                    categories[category]+=1
                    commands.append({'time_ms':event.get('time'),'category':category,'command':command})
                    for kind,pattern in [('job_wait',r'\blab\s+job\s+wait\b'),('job_poll',r'\blab\s+job\s+(?:list|show)\b'),
                                         ('sleep',r'\bsleep\s+\d'),('raw_artifact_read',r'artifacts/')]:
                        if re.search(pattern,command):categories[kind]+=1
                time_ms=event.get('time')
                if time_ms is not None:
                    first=time_ms if first is None else min(first,time_ms);last=time_ms if last is None else max(last,time_ms)
            elif event.get('type') == 'tool/result' and data.get('message',{}).get('isError'):
                failures+=1
    return {'calls':dict(calls),'command_categories':dict(categories),'native_error_results':failures,
            'first_tool_ms':first,'last_tool_ms':last,'commands':commands,
            'classification':'regex heuristic; scientific or mixed scripts require manual interpretation'}


def round_report(campaign, round_dir):
    lab=Lab.open(campaign);state=lab.store.read();records=read_json(round_dir/'round.json')
    before=read_json(round_dir/'before.json');exit_file=round_dir/'at-agent-exit.json'
    end=read_json(exit_file) if exit_file.exists() else read_json(round_dir/'live.json') if (round_dir/'live.json').exists() else before
    if end.get('boundary'):
        state = lab.store.read_at(end['boundary'])
    launches=[read_json(Path(p)/'launch.json') for p in records.get('launch_dirs',[]) if (Path(p)/'launch.json').exists()]
    if not launches:
        launches=[read_json(p) for p in (campaign/'launches').glob('*/launch.json')
                  if read_json(p).get('started_at','')>=records['started_at']]
    launch=launches[0] if launches else {}
    start=timestamp(launch.get('started_at',records['started_at']))
    deadline=start+launch.get('timeout_seconds',7200)
    cutoff=min(timestamp(end['at']), timestamp(launch.get('finished_at', end['at'])), deadline)
    before_ids=set(before['ids']['evaluation']);visible=set(end['ids']['evaluation'])
    current=[state[i] for i in visible-before_ids if timestamp(state[i].created_at)<=cutoff]
    previous=[state[i] for i in before_ids]
    candidates={i:o for i,o in state.items() if o.kind=='candidate'}
    jobs=[state[i] for i in set(end['ids']['job'])-set(before['ids']['job'])]
    seed=lab.workspace.context()['target']['seed_binder_sequence']
    report={'stage':records['stage'],'status':records['status'],'started_at':datetime.fromtimestamp(start,timezone.utc).isoformat(),
            'cutoff':datetime.fromtimestamp(cutoff,timezone.utc).isoformat(),'elapsed_seconds':cutoff-start,
            'science':eval_counts(current,candidates,seed,previous),
            'cumulative':eval_counts([state[i] for i in visible if timestamp(state[i].created_at)<=cutoff],candidates,seed),
            'outside_budget_evaluation_ids':[i for i in visible-before_ids if timestamp(state[i].created_at)>deadline],
            'job_execution':dict(Counter(j.execution for j in jobs)),
            'operations':dict(Counter(j.request['operation'] for j in jobs)),
            'errors':[{'id':j.id,'operation':j.request['operation'],'error':j.error} for j in jobs if j.error],
            'job_status_note':'Job states read at report time; exit and after snapshots retain round boundary IDs',
            'cancellation':records.get('cancellation')}
    new_designs=[e for e in current if candidates[e.candidate_id].sequence!=seed]
    report['first_nonseed_evaluation_seconds']=min((timestamp(e.created_at)-start for e in new_designs),default=None)
    report['first_nonseed_pass_seconds']=min((timestamp(e.created_at)-start for e in new_designs if e.verdict=='pass'),default=None)
    paths=[]
    for p in campaign.glob('launches/*/dsh-home/sessions/*/*/session.v4.jsonl*'):
        launch_path=p.parents[4]/'launch.json'
        if launch_path.is_file():
            ls=timestamp(read_json(launch_path).get('started_at',records['started_at']))
            if abs(ls-start)<1:paths.append(p)
    report['transcript']=transcript(paths, start, cutoff)
    new_ids = {e.id for e in current}
    reported_ids = [e for j in jobs for e in j.result.get('evaluation_ids', [])]
    report['reused_evaluation_references'] = sum(e not in new_ids for e in reported_ids)
    # Origin labels are descriptions, not claims of novelty; preserve multiple
    # methods when a sequence was independently produced more than once.
    methods = defaultdict(set)
    for obj in state.values():
        if isinstance(obj, CandidateSet):
            for member in obj.items:
                methods[member['candidate_id']].add(obj.method)
    report['pass_origins'] = {cid: sorted(methods[cid]) for cid in {e.candidate_id for e in current if e.verdict == 'pass'}}
    from lab.discovery import Discovery
    discovery = Discovery(lab, state)
    valid = [e for e in current if discovery.local.valid(e)]
    historical = set().union(*(set(c.sequence for c in cat.candidates.values()) for cat in discovery.history))
    historical_pass = set().union(*({cat.candidates[c].sequence for c in cat.passed()} for cat in discovery.history))
    historical_failed = set().union(*({cat.candidates[e.candidate_id].sequence for e in cat.evaluations
                                      if e.verdict == 'fail' and cat.valid(e)} for cat in discovery.history)) - historical_pass
    excluded = historical | {seed}
    for obj in state.values():
        if isinstance(obj, CandidateSet):
            for member in obj.items:
                if obj.method == 'imported' and (member.get('source') or obj.source).get('category') != 'modified':
                    excluded.add(candidates[member['candidate_id']].sequence)
    prior_measured = {candidates[e.candidate_id].sequence for e in previous if e.verdict in {'pass','fail'} and discovery.local.valid(e)}
    prior_pass = {candidates[e.candidate_id].sequence for e in previous if e.verdict == 'pass' and discovery.local.valid(e)}
    measured = {candidates[e.candidate_id].sequence for e in valid if e.verdict in {'pass','fail'}}
    passed = {candidates[e.candidate_id].sequence for e in valid if e.verdict == 'pass'}
    first_measured = measured - excluded - prior_measured
    report['research'] = {
        'first_evaluated_new_sequences': len(first_measured),
        'first_evaluated_new_sequence_passes': len(passed & first_measured),
        'additional_new_sequence_passes': len(passed - excluded - prior_pass),
        'historical_fail_now_pass': len((passed & historical_failed) - prior_pass),
        'historical_or_known_input_passes': len(passed & excluded),
        'incomplete_records': sum(e.verdict == 'incomplete' for e in valid),
        'input_issue_evaluations': [e.id for e in current if e not in valid],
        'new_pass_ids': sorted({e.candidate_id for e in valid if e.verdict == 'pass'
                               and candidates[e.candidate_id].sequence not in excluded | prior_pass}),
        'meaning': 'Sequence-deduplicated incremental outcomes; excludes seed, frozen historical sequences and known imports; no family threshold.'}
    return report


def utilization(rows, start, end, expected_interval=2):
    """Time-weighted % and nonzero duty; gaps above 3 cadences count as missing."""
    by_device=defaultdict(list)
    for r in rows:
        if 'utilization' in r:by_device[(r['host'],r['gpu'])].append(r)
    summary=[]
    for (host,gpu),samples in sorted(by_device.items()):
        samples.sort(key=lambda r:r['at']);weight=busy=integral=0.;maxmem=0
        for index,r in enumerate(samples):
            t=timestamp(r['at']);following=timestamp(samples[index+1]['at']) if index+1<len(samples) else t+expected_interval
            left=max(t,start);right=min(end,following,t+3*expected_interval)
            dt=max(0.,right-left)
            weight+=dt;integral+=r['utilization']*dt;busy+=dt*(r['utilization']>0)
            if dt:maxmem=max(maxmem,r['memory_mb'])
        summary.append({'host':host,'gpu':gpu,'observed_seconds':round(weight,3),
                        'coverage_fraction':weight/(end-start) if end>start else None,
                        'mean_utilization_pct':integral/weight if weight else None,
                        'nonzero_fraction':busy/weight if weight else None,'busy_seconds':round(busy,3),
                        'zero_seconds':round(weight-busy,3),'max_memory_mb':maxmem})
    return summary


def load_jsonl(path):
    if not path.exists():return []
    rows=[]
    for line in path.open():
        try:rows.append(json.loads(line))
        except ValueError:pass
    return rows


def compute_accounting(root, start, end):
    states = list((root/'infrastructure').glob('controller/events.state.json')) or list((root/'infrastructure').glob('*/controller/events.state.json'))
    if not states:
        return {}
    state = read_json(states[0])
    output = defaultdict(lambda: {'jobs': 0, 'queue_seconds': 0., 'lease_seconds': 0., 'states': Counter(), 'hosts': Counter()})
    labels = read_json(root/'manifest.json')['models']
    for job in state['jobs'].values():
        cwd = job['request'].get('cwd', '')
        label = next((name for name in labels if f'/{name}/campaign/' in cwd or cwd.endswith(f'/{name}/campaign')), None)
        if label is None:
            continue
        submitted = timestamp(job['submitted_at'])
        leased = timestamp(job['started_at']) if job.get('started_at') else end
        finished = timestamp(job['finished_at']) if job.get('finished_at') else end
        if finished < start or submitted > end:
            continue
        row = output[label]
        row['jobs'] += 1
        row['states'][job['status']] += 1
        row['hosts'][job.get('host', 'unassigned')] += 1
        row['queue_seconds'] += max(0., min(end, leased) - max(start, submitted))
        if job.get('started_at'):
            row['lease_seconds'] += max(0., min(end, finished) - max(start, leased))
    return {name: {k: dict(v) if isinstance(v, Counter) else round(v, 3) if isinstance(v, float) else v
                   for k,v in row.items()} for name,row in output.items()}


def cpu_accounting(root, start, end):
    rows = load_jsonl(root/'cpu-monitor.jsonl')
    hosts = defaultdict(list)
    for row in rows:
        if 'cpu_busy_pct' in row and start <= timestamp(row['at']) <= end:
            hosts[row['host']].append(row)
    from statistics import mean
    return {host: {'samples':len(values), 'coverage_start':values[0]['at'], 'coverage_end':values[-1]['at'],
                   'logical_cpus':values[0]['logical_cpus'], 'mean_cpu_busy_pct':mean(v['cpu_busy_pct'] for v in values),
                   'mean_iowait_pct':mean(v['cpu_iowait_pct'] for v in values),
                   'mean_kangti_cores':{kind:mean(v.get('kangti_cpu_cores',{}).get(kind,0) for v in values)
                                        for kind in ['science','lab','compute','harness','other']},
                   'limitation':'began after cold startup; process counters omit processes that exited between samples'}
            for host, values in hosts.items()}


def collect(root):
    manifest=read_json(root/'manifest.json');result={'at':datetime.now(timezone.utc).isoformat(),'manifest':manifest,'models':{}}
    all_rounds=[]
    for label in manifest['models']:
        rounds=[round_report(root/label/'campaign',root/label/stage) for stage in manifest['rounds']
                if (root/label/stage/'round.json').is_file()]
        rounds.sort(key=lambda r:r['started_at']);result['models'][label]=rounds;all_rounds.extend(rounds)
    if all_rounds:
        start=min(timestamp(r['started_at']) for r in all_rounds);end=max(timestamp(r['cutoff']) for r in all_rounds)
        rows=load_jsonl(root/'gpu-monitor.jsonl')
        result['gpu_devices']=utilization(rows,start,end,expected_interval=manifest.get('telemetry_interval_seconds',2))
        allocated={(w['host'],w['gpu']) for w in manifest['pool']['workers']}
        active=[r for r in result['gpu_devices'] if (r['host'],r['gpu']) in allocated]
        seconds=sum(r['observed_seconds'] for r in active)
        result['gpu_allocated']={'devices':len(active),'mean_utilization_pct':sum((r['mean_utilization_pct'] or 0)*r['observed_seconds'] for r in active)/seconds if seconds else None,
                                 'busy_fraction':sum(r['busy_seconds'] for r in active)/seconds if seconds else None,
                                 'device_hours':seconds/3600,'start':start,'end':end}
        result['compute_accounting'] = compute_accounting(root, start, end)
        result['cpu_accounting'] = cpu_accounting(root, start, end)
    return result


def render_series(root, result):
    lines=['# 多靶点探索进度与结果','',
           '每轮使用新 Agent 会话，继承同靶点记录并使用启动时提供的历史范围。',
           '新增按序列去重并排除 seed、已知导入和冻结历史已有序列；历史失败后首次通过另列，不作为新序列发现。', '',
           '| 靶点 / chain | 轮次 | 状态 | 首次评价新序列 | 其中 pass | 新增通过序列 | 历史失败转通过 |',
           '|---|---|---|---:|---:|---:|---:|']
    for label, model in result['manifest']['models'].items():
        existing={r['stage']:r for r in result['models'][label]}
        for stage in result['manifest']['rounds']:
            r=existing.get(stage)
            if not r:
                lines.append(f'| {label} | {stage} | 尚未开始 | — | — | — | — |')
                continue
            s=r['research']
            lines.append(f'| {label} | {stage} | {r["status"]} | {s["first_evaluated_new_sequences"]} | '
                         f'{s["first_evaluated_new_sequence_passes"]} | {s["additional_new_sequence_passes"]} | {s["historical_fail_now_pass"]} |')
    gpu=result.get('gpu_allocated') or {}
    if gpu.get('mean_utilization_pct') is not None:
        lines += ['',f'已分配 GPU 的时间加权平均利用率：{gpu["mean_utilization_pct"]:.1f}%；'
                  f'采样覆盖 {gpu["device_hours"]:.2f} GPU 小时。']
    lines += ['', '阈值和评价协议保持冻结；新颖性需结合来源判断，序列数量不代表独立家族数。',
              '逐轮边界、超预算结果、失败规则、调用统计与原始证据见 analysis.json 和各轮 before/at-agent-exit/after 快照。', '']
    (root/'results.md').write_text('\n'.join(lines))


def main():
    import signal
    import threading
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path)
    p.add_argument('--watch',action='store_true')
    args=p.parse_args();root=args.root.resolve();stop=threading.Event()
    signal.signal(signal.SIGTERM,lambda *_:stop.set());signal.signal(signal.SIGINT,lambda *_:stop.set())
    while not stop.is_set():
        result=collect(root)
        write_json(args.output or root/'analysis.json',result)
        render_series(root,result)
        print(json.dumps({'at':result['at'],'rounds':{k:[{'stage':r['stage'],'status':r['status'],
              'new_pass':r['science']['additional_unique_pass']} for r in v] for k,v in result['models'].items()},
              'gpu_allocated':result.get('gpu_allocated')},ensure_ascii=False),flush=True)
        if not args.watch or (root/'finalized.json').exists():break
        stop.wait(60)


if __name__=='__main__':main()
