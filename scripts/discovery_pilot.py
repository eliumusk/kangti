"""Paired real Agent sessions with frozen history and dedicated, equal compute pools."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
from lab import Lab
from lab.discovery import Catalogue, Discovery
from lab.domain import CandidateSet, Evaluation
from lab.history import scientific_identity
from compute.client import ComputeClient
from exploration_series import cancel_active, cleanup_session, snapshot
from exploration_report import transcript
from gpu_pool import start_worker, stop_worker
from utils import file_hash, now, read_json, write_json

PYTHON = ROOT / 'assets/envs/biology/bin/python'
STOP = __import__('threading').Event()


def epoch(value):
    from datetime import datetime
    return datetime.fromisoformat(value).timestamp()


def boundary_at(source, cutoff):
    boundary = {'sequence': 0, 'sha256': None}
    with (source / 'journal.jsonl').open() as stream:
        for line in stream:
            event = json.loads(line)
            if event['at'] > cutoff:
                break
            boundary = {'sequence': event['seq'], 'sha256': event['sha256']}
    Lab.open(source).store.read_at(boundary)
    return boundary


def tree_identity():
    """Pin code and scientific environment manifests, including files absent from HEAD."""
    from utils import digest
    paths = subprocess.check_output(['git', 'ls-files', 'src', 'scripts', 'docs/prompts', 'assets/manifests',
                                     'config.toml', 'containers'], cwd=ROOT, text=True).splitlines()
    hashes = {p: file_hash(ROOT / p) for p in paths if (ROOT / p).is_file()}
    return {'sha256': digest(hashes), 'files': hashes}


def prepare(root, source, cutoff, seconds, pairs):
    if root.exists():
        raise ValueError('Pilot output directory must be new')
    root.mkdir(parents=True)
    lab = Lab.open(source)
    scope = {'version': 1, 'target': lab.campaign.target, 'mode': 'shared', 'captured_at': now(),
             'sources': [{'path': str(source), 'campaign_id': lab.campaign.id, 'site': lab.campaign.site,
                          'contract_sha256': lab.campaign.contract_sha256,
                          'scientific_identity': scientific_identity(lab), 'boundary': boundary_at(source, cutoff)}],
             'unavailable': [], 'deferred': []}
    write_json(root / 'history-scope.json', scope)
    task = (ROOT / 'docs/prompts/tasks/schema2-open-exploration-20261106.md').read_text() + f'''

## 本轮条件

你是一个新的 warm-start 会话，已提供同靶点一次完整探索的冻结事实。先查询 lab show history，
复用有依据的候选/结构/评价与失败观察，再根据当前证据选择下一步。历史不在本 campaign 的输入，
需要时通过 import --kind history 显式导入并评价；历史已有序列不算本轮新发现。
本轮预算 {seconds} 秒，包含查询、排队、计算和收尾。可利用公共资料，不能读取其他会话结果。
独立任务可提交计算池。外层在退出时保存边界并取消未结束任务，超预算结果不计本轮成果。
'''
    (root / 'task.md').write_text(task)
    manifest = {'created_at': now(), 'status': 'prepared', 'target': lab.campaign.target,
                'site': lab.campaign.site, 'source_campaign': str(source), 'source_cutoff': cutoff,
                'source_boundary': scope['sources'][0]['boundary'], 'history_sha256': file_hash(root / 'history-scope.json'),
                'model': 'qwen3.8-flash', 'seconds': seconds, 'pairs': pairs,
                'task_sha256': file_hash(root / 'task.md'), 'code_identity': tree_identity(),
                'code_revision': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                'arms': ['standard', 'discovery'], 'gpus_per_session': 1,
                'schedule': 'all pairs concurrent, separate one-GPU pools; arm GPU order alternates by pair',
                'analysis_definition': 'New unique passes exclude frozen-history sequences, seed and externally imported known sequences; CDR differences are descriptive, no family cutoff.'}
    write_json(root / 'manifest.json', manifest)
    return manifest


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def drain_pool(client, state_path, timeout=30):
    """Drain this session's dedicated pool even if a Lab subprocess died early."""
    deadline = time.monotonic() + timeout
    requested = set()
    while True:
        state = read_json(state_path)
        active = [j['id'] for j in state['jobs'].values() if j['status'] in {'queued', 'running'}]
        for jid in active:
            client.call('/v1/jobs/cancel', {'id': jid})
            requested.add(jid)
        status = client.status()
        if not any(status['jobs'].get(s, 0) for s in ('queued', 'running')):
            return {'requested': sorted(requested), 'still_active': [], 'status': status}
        if time.monotonic() >= deadline:
            raise RuntimeError('Dedicated pool still has active requests after cancellation')
        time.sleep(.2)


def run_arm(root, pair, arm, manifest):
    directory = root / f'pair-{pair:02d}' / arm
    directory.mkdir(parents=True, exist_ok=False)
    base_gpu = (pair - 1) * 2
    gpu = base_gpu + (0 if arm == ('standard' if pair % 2 else 'discovery') else 1)
    pool_dir = directory / 'infrastructure/controller'
    workers_dir = directory / 'infrastructure/workers'
    pool_dir.mkdir(parents=True)
    port = free_port()
    endpoint = f'http://127.0.0.1:{port}'
    environment = os.environ | {'PYTHONPATH': str(ROOT / 'src'), 'PYTHONDONTWRITEBYTECODE': '1',
                                 'KANGTI_LAB_PARALLEL_EVALUATIONS': '2'}
    controller = launcher = client = None
    worker_record = workers_dir / f'{socket.gethostname()}-gpu{gpu}.json'
    campaign = directory / 'campaign'
    record = {'pair': pair, 'arm': arm, 'gpu': gpu, 'host': socket.gethostname(), 'status': 'starting',
              'created_at': now(), 'campaign': str(campaign)}
    write_json(directory / 'session.json', record)
    try:
        with (pool_dir / 'console.log').open('w') as log:
            controller = subprocess.Popen([str(PYTHON), '-m', 'compute.controller', '--host', '127.0.0.1',
                '--port', str(port), '--workspace', str(pool_dir)], cwd=ROOT, env=environment,
                stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        deadline = time.monotonic() + 20
        while not (pool_dir / 'controller.json').exists():
            if controller.poll() is not None or time.monotonic() > deadline:
                raise RuntimeError('Controller did not start')
            STOP.wait(.2)
        token = pool_dir / 'token'
        start_worker(argparse.Namespace(host=socket.gethostname(), gpu=gpu, endpoint=endpoint,
            token_file=token, workers_dir=workers_dir, run_name=root.name,
            capability=[], resident=None, share_group=None, instance=None))
        client = ComputeClient(endpoint, token.read_text().strip())
        deadline = time.monotonic() + 25
        while not client.status().get('workers'):
            if time.monotonic() > deadline:
                raise RuntimeError('Worker did not register')
            STOP.wait(.2)
        if STOP.is_set():
            raise InterruptedError('Pilot stopped before Agent launch')
        argv = [str(PYTHON), '-m', 'lab.launch', '--root', str(campaign), '--target', manifest['target'],
                '--site', manifest['site'], '--task', str(root / 'task.md'), '--harness', 'dsh',
                '--model', manifest['model'], '--timeout-seconds', str(manifest['seconds']),
                '--feedback', arm, '--history-scope-file', str(root / 'history-scope.json'),
                '--compute-endpoint', endpoint, '--compute-token-file', str(token)]
        with (directory / 'launcher.log').open('w') as log:
            launcher = subprocess.Popen(argv, cwd=ROOT, env=environment, stdin=subprocess.DEVNULL,
                stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        record.update(status='running', launcher_pid=launcher.pid, controller_pid=controller.pid,
                      started_at=now(), endpoint=endpoint)
        write_json(directory / 'session.json', record)
        deadline = time.monotonic() + manifest['seconds'] + 180
        with (directory / 'compute-monitor.jsonl').open('w') as telemetry:
            while launcher.poll() is None:
                telemetry.write(json.dumps({'at': now(), **client.status()}) + '\n')
                telemetry.flush()
                if STOP.is_set() or time.monotonic() > deadline:
                    for p in campaign.glob('launches/*/launch.json'):
                        launch = read_json(p)
                        if launch.get('status') == 'running' and launch.get('container'):
                            subprocess.run(['docker', 'stop', '--time', '10', launch['container']], capture_output=True, timeout=25)
                    launcher.terminate()
                    try:
                        launcher.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        launcher.kill()
                    break
                STOP.wait(5)
        launches = list(campaign.glob('launches/*/launch.json'))
        if not launches:
            raise RuntimeError('No Agent launch record')
        launch = read_json(launches[-1])
        lab = Lab.open(campaign)
        write_json(directory / 'at-agent-exit.json', snapshot(lab))
        record.update(status=launch['status'], agent_exited_at=now(), returncode=launcher.returncode,
                      launch_dir=str(launches[-1].parent), launch_started_at=launch['started_at'],
                      prompt_sha256=launch['prompt_sha256'], history_sha256=launch['history_sha256'])
        record['cancellation'] = cancel_active(lab)
        write_json(directory / 'after.json', snapshot(lab))
        write_json(directory / 'pool-final.json', client.status())
        record['finished_at'] = now()
        write_json(directory / 'session.json', record)
        return record
    except Exception as exc:
        record.update(status='supervisor_error', finished_at=now(), error=f'{type(exc).__name__}: {exc}')
        write_json(directory / 'session.json', record)
        return record
    finally:
        if launcher is not None and launcher.poll() is None:
            for p in campaign.glob('launches/*/launch.json'):
                launch = read_json(p)
                if launch.get('container') and launch.get('status') == 'running':
                    subprocess.run(['docker', 'stop', '--time', '10', launch['container']], capture_output=True, timeout=25)
            launcher.terminate()
            try:
                launcher.wait(timeout=15)
            except subprocess.TimeoutExpired:
                launcher.kill()
        if (campaign / 'lab.json').exists():
            lab = Lab.open(campaign)
            cancel_active(lab)
            for session in campaign.glob('launches/*'):
                if (session / 'launch.json').is_file():
                    cleanup_session(session, campaign)
        try:
            if client is not None:
                write_json(directory / 'pool-drain.json', drain_pool(client, pool_dir / 'events.state.json'))
        finally:
            if worker_record.is_file():
                stop_worker(argparse.Namespace(record=worker_record))
            if controller is not None:
                controller.terminate()
                try:
                    controller.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    controller.kill()


def report_arm(directory, manifest):
    record = read_json(directory / 'session.json')
    if not (directory / 'campaign/lab.json').exists():
        return record
    lab = Lab.open(directory / 'campaign')
    start = epoch(record.get('launch_started_at', record.get('started_at', record['created_at'])))
    launch_path = Path(record['launch_dir']) / 'launch.json' if record.get('launch_dir') else None
    launch = read_json(launch_path) if launch_path and launch_path.is_file() else {}
    cutoff = min(start + manifest['seconds'], epoch(launch.get('finished_at') or record.get('agent_exited_at') or now()))
    from datetime import datetime, timezone
    boundary = boundary_at(lab.workspace.root, datetime.fromtimestamp(cutoff, timezone.utc).isoformat())
    state = lab.store.read_at(boundary)
    evaluations = [o for o in state.values() if isinstance(o, Evaluation)]
    discovery = Discovery(lab, state)
    historical_candidates = set().union(*(set(c.sequence for c in cat.candidates.values()) for cat in discovery.history))
    historical_passes = set().union(*({cat.candidates[cid].sequence for cid in cat.passed()} for cat in discovery.history))
    excluded = historical_candidates | {lab.workspace.context()['target']['seed_binder_sequence']}
    for obj in state.values():
        if isinstance(obj, CandidateSet) and obj.method == 'imported':
            for item in obj.items:
                if (item.get('source') or obj.source).get('category') != 'modified':
                    excluded.add(state[item['candidate_id']].sequence)
    valid = [e for e in evaluations if discovery.local.valid(e)]
    measured = {e.candidate_id for e in valid if e.verdict in {'pass', 'fail'}}
    passed = {e.candidate_id for e in valid if e.verdict == 'pass'}
    eligible = {cid for cid in measured if state[cid].sequence not in excluded}
    new_pass = passed & eligible
    first_pass = {cid: min((e for e in valid if e.candidate_id == cid and e.verdict == 'pass'), key=lambda e: e.created_at)
                  for cid in new_pass}
    history_refs = [r for r in discovery.references(manifest['created_at']) if r['campaign_id'] != lab.campaign.id]
    details = []
    from lab.facts import Facts
    facts = Facts(lab, state)
    for cid in sorted(new_pass, key=lambda c: first_pass[c].created_at):
        row = discovery.compare(cid, history_refs)
        submission = state.get(first_pass[cid].job_id)
        prior_cutoff = submission.created_at if submission else first_pass[cid].created_at
        row.update(sequence=state[cid].sequence, seconds_to_pass=epoch(first_pass[cid].created_at) - start,
                   nearest_pass_at_submission=discovery.compare(cid, discovery.references(prior_cutoff)))
        row['origins'] = facts.origins_for(state[cid])
        details.append(row)
    transcripts = transcript(list(lab.workspace.root.glob('launches/*/dsh-home/sessions/*/*/session.v4.jsonl*')), start, cutoff)
    transcripts.pop('commands', None)
    compute = read_json(directory / 'infrastructure/controller/events.state.json')
    costs = {'requests': len(compute['jobs']), 'leased_requests': 0, 'lease_seconds': 0., 'queue_seconds': 0.,
             'active_at_shutdown': [], 'includes_cleanup': True}
    cost_end = epoch(record.get('finished_at') or record.get('agent_exited_at') or now())
    for job in compute['jobs'].values():
        if job['status'] in {'queued', 'running'}:
            costs['active_at_shutdown'].append(job['id'])
        queue_end = epoch(job.get('started_at') or job.get('finished_at') or record.get('finished_at') or now())
        costs['queue_seconds'] += max(0, min(queue_end, cost_end) - epoch(job['submitted_at']))
        if not job.get('started_at'):
            continue
        costs['leased_requests'] += 1
        costs['lease_seconds'] += max(0, epoch(job.get('finished_at') or now()) - epoch(job['started_at']))
    valid_pass_profiles = [discovery.profile(cid) for cid in new_pass]
    numbered = [p for p in valid_pass_profiles if p is not None]
    return record | {'cutoff_epoch': cutoff, 'boundary': boundary, 'elapsed_seconds': cutoff - start,
        'new_evaluated_sequences': len(eligible), 'new_pass_sequences': len(new_pass),
        'new_pass_rate': len(new_pass) / len(eligible) if eligible else None,
        'historical_fail_now_pass': len({state[c].sequence for c in passed} & (historical_candidates - historical_passes)),
        'input_issue_evaluations': [e.id for e in evaluations if e not in valid],
        'incomplete_evaluations': sum(e.verdict == 'incomplete' for e in evaluations),
        'cdr_observations': {'numbered_new_pass_sequences': len(numbered),
                             'distinct_exact_cdr_tuples': len(set(numbered)),
                             'numbering_missing': len(valid_pass_profiles) - len(numbered),
                             'not_a_family_count': True},
        'new_pass_details': details, 'compute': costs, 'transcript': transcripts,
        'llm_usage': {'status': 'not_extracted', 'note': 'No inference token estimate substituted for provider usage.'}}


def report(root):
    manifest = read_json(root / 'manifest.json')
    rows = [report_arm(p.parent, manifest) for p in sorted(root.glob('pair-*/*/session.json'))
            if read_json(p).get('status') not in {'running', 'starting'}]
    value = {'at': now(), 'manifest': manifest, 'sessions': rows,
             'analysis_revision': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
             'limitation': 'Three paired runs on one target; descriptive sequence differences are not biological families or statistical proof.'}
    write_json(root / 'analysis.json', value)
    lines = ['# 同历史 warm-start 反馈对照', '',
             '| 配对 | 反馈 | 状态 | 新序列评价 | 新通过 | GPU lease 小时 |', '|---|---|---|---:|---:|---:|']
    for row in rows:
        lines.append(f"| {row['pair']} | {row['arm']} | {row['status']} | {row.get('new_evaluated_sequences', 0)} | "
                     f"{row.get('new_pass_sequences', 0)} | {row.get('compute', {}).get('lease_seconds', 0)/3600:.3f} |")
    lines += ['', value['limitation'], '编号距离、来源和首次通过时间见 analysis.json。GPU/CPU 遥测不进入 Agent 观察。', '']
    (root / 'results.md').write_text('\n'.join(lines))
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--source', type=Path)
    p.add_argument('--cutoff')
    p.add_argument('--seconds', type=int, default=1800)
    p.add_argument('--pairs', type=int, default=3)
    p.add_argument('--report-only', action='store_true')
    args = p.parse_args()
    root = args.root.resolve()
    if args.report_only:
        report(root)
        return
    if not args.source or not args.cutoff or not 1 <= args.pairs <= 4:
        p.error('source, cutoff and 1..4 pairs are required')
    if subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True).strip():
        raise RuntimeError('Commit implementation before running paired experiments')
    from gpu_pool_fleet import gpu_health
    from gpu_pool import host_spec
    health = gpu_health(host_spec(socket.gethostname()))
    if any(health.get(i, {}).get('cuda_error') != 0 or health[i]['free_mb'] < 20000 or health[i]['utilization'] > 5
           for i in range(2 * args.pairs)):
        raise RuntimeError('Selected GPUs are not all healthy and idle')
    manifest = prepare(root, args.source.resolve(), args.cutoff, args.seconds, args.pairs)
    write_json(root / 'gpu-health.json', health)
    manifest.update(started_at=now(), status='running')
    write_json(root / 'manifest.json', manifest)
    signal.signal(signal.SIGTERM, lambda *_: STOP.set())
    signal.signal(signal.SIGINT, lambda *_: STOP.set())
    with ThreadPoolExecutor(max_workers=2 * args.pairs) as pool:
        futures = [pool.submit(run_arm, root, pair, arm, manifest)
                   for pair in range(1, args.pairs + 1) for arm in manifest['arms']]
        for future in as_completed(futures):
            result = future.result()
            print(json.dumps({k: result.get(k) for k in ['pair', 'arm', 'status', 'error']}, ensure_ascii=False), flush=True)
            report(root)
    manifest.update(status='finished', finished_at=now(), code_identity_at_exit=tree_identity())
    write_json(root / 'manifest.json', manifest)
    report(root)
    write_json(root / 'finished.json', {'at': now(), 'sessions': len(futures),
                                       'code_unchanged': manifest['code_identity'] == manifest['code_identity_at_exit']})


if __name__ == '__main__':
    main()
