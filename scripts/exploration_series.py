"""Run concurrent model chains, each cold -> warm1 -> warm2, with durable snapshots.

The manifest assigns a shared, already health-checked pool. Each model retains its
own campaign but receives a fresh harness conversation per round. No cross-model
history is exposed. This supervisor never selects scientific candidates or rules.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab import Lab
from lab.jobs import Jobs
from utils import now, read_json, write_json, file_hash

PYTHON = ROOT / 'assets/envs/biology/bin/python'
STOP = threading.Event()


def snapshot(lab):
    state = lab.store.read()
    return {'at': now(), 'summary': lab.summary(),
            'ids': {kind: sorted(x.id for x in state.values() if x.kind == kind)
                    for kind in ['candidate', 'structure', 'candidate_set', 'prediction', 'measurement', 'evaluation', 'job', 'experiment', 'note', 'evidence']}}


def cleanup_session(session, campaign):
    record = read_json(session / 'launch.json')
    pid = record.get('service_pid')
    if pid:
        try:
            args = Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')
            if b'lab.server' in args and str(campaign).encode() in args:
                os.kill(pid, signal.SIGTERM)
        except (ProcessLookupError, FileNotFoundError):
            pass
    address = session / 'service-address.json'
    if address.exists():
        endpoint = read_json(address).get('endpoint', '')
        if endpoint.startswith('unix:/tmp/kangti-lab-'):
            socket_dir = Path(endpoint[5:]).parent
            (socket_dir / 'lab.sock').unlink(missing_ok=True)
            try: socket_dir.rmdir()
            except OSError: pass
    for name in ['lab-token','dsh-home/.credentials.yaml','codex-home/auth.json']:
        (session / name).unlink(missing_ok=True)
    (campaign / 'inputs/client.json').unlink(missing_ok=True)


def cancel_active(lab):
    jobs = Jobs(lab)
    active = [j for j in jobs.list() if j.execution in {'queued','running'}]
    for job in active:
        jobs.cancel(job.id)
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        remaining = [j for j in jobs.list() if j.execution in {'queued','running'}]
        if not remaining:
            return {'requested': [j.id for j in active], 'still_active': []}
        time.sleep(1)
    return {'requested': [j.id for j in active], 'still_active': [j.id for j in remaining]}


def task_text(base, stage, previous, seconds):
    boundary = ('这是本模型 cold 轮。没有前轮实验经验；不要读取其他 campaign。公开资料、提供的 seed 和当前轮证据允许使用。'
                if stage == 'cold' else
                f'这是本模型 {stage} 轮。你是一个新的 Agent 会话，继承同一 campaign 前轮保存的候选、结构、评价、笔记和草稿。先读现有记录与 scratch/previous-round-summary.md，再提出下一假设。不得把已完成评价、已有 pass 或重复提交记为本轮新增结果。')
    return base + f'''\n\n## 本轮固定条件\n\n- 阶段：{stage}；时限 {seconds} 秒。只继承本模型此前阶段，不读取其他模型结果。\n- {boundary}\n- 可用共享计算池允许提交多个独立任务并行；先提交有独立科学目的的批次，再用 job wait 等结果。每个批次和并行路线应有清楚假设，不为显卡忙碌而制造无意义计算。\n- 在前一步证据尚未返回时，只开展不依赖该结果的独立工作。允许计算排队，但不自行修改 GPU/worker 配置。\n- 结束前核对所有 Job；外层会在本轮结束时记录边界并取消未完成任务。下一 warm 轮从保留事实恢复，超时后的计算不计入本轮预算内产出。\n'''


def chain_identity(model, manifest):
    target = model.get('target', manifest.get('target'))
    site = model.get('site', manifest.get('site'))
    if not target or not site:
        raise ValueError('Each chain requires an explicit target and site')
    return target, site


def write_handoff(lab, sessions=()):
    """Carry verified objects and saved conclusions into the next conversation."""
    evaluations = lab.list('evaluation')
    complete = {e.candidate_id for e in evaluations if e.verdict in {'pass', 'fail'}}
    passed = {e.candidate_id for e in evaluations if e.verdict == 'pass'}
    lines = [f'# {lab.campaign.target} 前轮交接', '',
             f'已有 {len(complete)} 个唯一序列完成评价，{len(passed)} 个曾通过。'
             '这些都是本轮开始前的历史结果，不计为本轮新增。', '',
             '候选、结构、评价、experiment 和 note 均在当前 campaign 中；失败和未完成也保留。'
             '先读取已有证据，已完成的实验需要另开 experiment 后提交新假设。', '',
             '## 已有通过对象', '']
    for e in evaluations:
        if e.verdict == 'pass':
            lines.append(f'- {e.candidate_id} / {e.structure_id} / {e.id}')
    lines += ['', '## 已有实验', '']
    for experiment in lab.list('experiment'):
        lines.append(f'- {experiment.id} ({experiment.status}): {experiment.hypothesis}')
        if experiment.conclusion: lines.append(experiment.conclusion)
    lines += ['', '已有笔记 ID：' + ', '.join(n.id for n in lab.list('note')), '']
    for session in sessions:
        console = session/'console.log'
        if console.is_file() and console.stat().st_size:
            lines += ['## 前轮 Agent 原始总结（以正式对象为准）', '', console.read_text()]
    path = lab.workspace.root/'scratch/previous-round-summary.md'
    path.write_text('\n'.join(lines))
    return path


def validate_chains(root, models, manifest, resume):
    campaigns = set()
    for label, model in models.items():
        target, site = chain_identity(model, manifest)
        campaign = (root/label/'campaign').resolve()
        if campaign in campaigns:
            raise ValueError('Concurrent chains must have separate campaigns')
        campaigns.add(campaign)
        if resume:
            lab = Lab.open(campaign)
            if (lab.campaign.target, lab.campaign.site) != (target, site):
                raise ValueError(f'{label}: campaign target/site differs from chain manifest')
            if any(j.execution in {'queued', 'running'} for j in Jobs(lab).list()):
                raise RuntimeError(f'{label}: previous scientific work is still active')
            for path in (campaign/'launches').glob('*/launch.json'):
                launch = read_json(path)
                if launch.get('status') == 'running':
                    raise RuntimeError(f'{label}: previous Agent launch has no terminal record')


def run_chain(root, label, model, manifest, resume=False):
    directory = root / label
    directory.mkdir(exist_ok=True)
    campaign = (directory / 'campaign').resolve()
    target, site = chain_identity(model, manifest)
    lab = Lab.open(campaign) if resume else Lab.initialize(campaign, target, site, kind='experiment')
    seconds = manifest['round_seconds']
    base = (ROOT / 'docs/prompts/tasks/schema2-open-exploration-20261106.md').read_text()
    records = []
    if resume:
        sessions = sorted((campaign/'launches').glob('*/launch.json'),
                          key=lambda p: read_json(p).get('started_at',''))
        write_handoff(lab, [sessions[-1].parent] if sessions else [])
    for index, stage in enumerate(manifest['rounds']):
        if STOP.is_set():break
        phase_dir = directory / stage
        if resume and (phase_dir/'round.json').exists():
            previous = read_json(phase_dir/'round.json')
            if previous['status'] in {'completed','timeout'} and not previous.get('cancellation',{}).get('still_active'):
                records.append(previous)
                write_handoff(lab, [Path(p) for p in previous.get('launch_dirs',[])])
                continue
            if previous['status'] != 'launch_error':
                raise RuntimeError(f"Refusing to restart an unverified round: {stage}/{previous['status']}")
            pid = previous.get('launcher_pid')
            if pid and Path(f'/proc/{pid}/cmdline').exists() and b'lab.launch' in Path(f'/proc/{pid}/cmdline').read_bytes():
                raise RuntimeError('Previous launcher is still live')
            archive = directory/'failed-attempts'
            archive.mkdir(exist_ok=True)
            phase_dir.rename(archive/f'{stage}-{int(time.time())}')
        phase_dir.mkdir()
        task = phase_dir / 'task.md'
        task.write_text(task_text(base, stage, records, seconds))
        before = snapshot(lab)
        write_json(phase_dir / 'before.json', before)
        if stage != 'cold':
            import shutil
            shutil.copyfile(campaign/'scratch/previous-round-summary.md',phase_dir/'inherited-history.md')
        existing = set((campaign / 'launches').glob('*')) if (campaign / 'launches').exists() else set()
        argv = [str(PYTHON), '-m','lab.launch','--root',str(campaign),'--target',target,
                '--site',site,'--kind','experiment','--task',str(task),
                '--harness','dsh','--model',model['model'],'--timeout-seconds',str(seconds),
                '--compute-endpoint',manifest['pool']['local_endpoint'],
                '--compute-token-file',manifest['pool']['token_file'],
                '--resident-models',','.join(manifest['pool'].get('resident_models',[]))]
        env = os.environ | {'PYTHONPATH':str(ROOT/'src'),'PYTHONDONTWRITEBYTECODE':'1',
                            'KANGTI_LAB_PARALLEL_EVALUATIONS':str(manifest.get('parallel_evaluations',2))}
        started = now()
        with (phase_dir/'launcher.log').open('w') as log:
            process = subprocess.Popen(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,
                                       stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            record={'model':label,'stage':stage,'started_at':started,'status':'running','launcher_pid':process.pid,
                    'target':target,'site':site,'contract_sha256':lab.campaign.contract_sha256,
                    'seconds':seconds,'task_sha256':file_hash(task),'campaign':str(campaign),'before':str(phase_dir/'before.json')}
            write_json(phase_dir/'round.json',record)
            print(json.dumps({'model':label,'stage':stage,'status':'started','at':started}),flush=True)
            deadline=time.monotonic()+seconds+180
            while process.poll() is None:
                write_json(phase_dir/'live.json',snapshot(lab))
                if STOP.is_set() or time.monotonic()>deadline:
                    sessions=set((campaign/'launches').glob('*'))-existing
                    for session in sessions:
                        launch=session/'launch.json'
                        if launch.exists() and read_json(launch).get('container'):
                            subprocess.run(['docker','stop','--time','10',read_json(launch)['container']],capture_output=True,timeout=25)
                    process.terminate()
                    try:process.wait(timeout=20)
                    except subprocess.TimeoutExpired:process.kill();process.wait()
                    break
                STOP.wait(15)
        launch_dirs=set((campaign/'launches').glob('*'))-existing
        launches=[(s,read_json(s/'launch.json')) for s in launch_dirs if (s/'launch.json').exists()]
        at_exit=snapshot(lab)
        write_json(phase_dir/'at-agent-exit.json',at_exit)
        record.update(returncode=process.returncode,agent_exited_at=now(),
                      launch_dirs=[str(s) for s,_ in launches],
                      status=launches[0][1]['status'] if len(launches)==1 else 'launch_error')
        write_json(phase_dir/'round.json',record)
        cancellation=cancel_active(lab)
        write_json(phase_dir/'after.json',snapshot(lab))
        for session,launch in launches:
            if not cancellation['still_active']:cleanup_session(session,campaign)
        write_handoff(lab, [session for session,_ in launches])
        record.update(finished_at=now(),cancellation=cancellation,after=str(phase_dir/'after.json'))
        write_json(phase_dir/'round.json',record)
        records.append(record)
        write_json(directory/'series.json',records)
        print(json.dumps({'model':label,'stage':stage,'status':record['status'],'summary':lab.summary()}),flush=True)
        if cancellation['still_active'] or record['status']=='launch_error' or (process.returncode and not launches):
            raise RuntimeError(f'{label}/{stage} cannot advance safely: {record}')
    return records


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--models',help='Subset of model labels; used to resume an ended chain')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args();root=args.root.resolve();manifest=read_json(root/'manifest.json')
    models = {k:v for k,v in manifest['models'].items() if not args.models or k in args.models.split(',')}
    if not models:raise ValueError('No selected chains')
    import fcntl
    lock=(root/'series.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    validate_chains(root,models,manifest,args.resume)
    subprocess.run([str(ROOT/'assets/envs/germinal/bin/python'),
                    str(ROOT/'src/lab/tools/germinal_runtime.py'),'--check-packages'],
                   check=True,capture_output=True,text=True,timeout=30)
    manifest.update(started_at=manifest.get('started_at') or now(),
                    code_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                    prompt_sha256=file_hash(ROOT/'docs/prompts/lab.md'))
    write_json(root/'manifest.json',manifest)
    signal.signal(signal.SIGTERM,lambda *_:STOP.set());signal.signal(signal.SIGINT,lambda *_:STOP.set())
    results={}
    with ThreadPoolExecutor(max_workers=len(models)) as executor:
        futures={executor.submit(run_chain,root,label,model,manifest,args.resume):label for label,model in models.items()}
        for future in as_completed(futures):
            label=futures[future]
            try:results[label]={'status':'completed','rounds':future.result()}
            except Exception as exc:
                results[label]={'status':'failed','error':str(exc)}
                print(json.dumps({'chain':label,**results[label]}),flush=True)
            write_json(root/label/'chain-result.json',results[label])
            write_json(root/'series-results.json',results)
    write_json(root/'finished.json',{'at':now(),'models':{k:v['status'] for k,v in results.items()}})
    return 0 if all(v['status']=='completed' for v in results.values()) else 1


if __name__=='__main__':
    raise SystemExit(main())
