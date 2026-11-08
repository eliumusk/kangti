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
from lab.facts import summarize
from lab.jobs import Jobs
from kernel.utils import now, read_json, write_json, file_hash

PYTHON = ROOT / 'assets/envs/biology/bin/python'
STOP = threading.Event()


class LaunchSlots:
    """Reserve spaced launch times for all chains and all rounds in one series."""
    def __init__(self, interval=0):
        self.interval = interval
        self.next_at = 0.
        self.lock = threading.Lock()

    def wait(self):
        with self.lock:
            due = max(time.monotonic(), self.next_at)
            self.next_at = due + self.interval
        return not STOP.wait(max(0., due - time.monotonic()))


def snapshot(lab):
    boundary = lab.store.boundary()
    state = lab.store.read_at(boundary)
    return {'at': now(), 'boundary': boundary, 'summary': summarize(lab),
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


def task_text(base, stage, seconds, history_mode='shared'):
    if history_mode not in {'shared', 'isolated'}:
        raise ValueError('history mode must be shared or isolated')
    scope = ('不要读取其他 campaign；只使用本 campaign 已有记录。' if history_mode == 'isolated' else
             '可查询启动时提供的同靶点事实池；其他 campaign 正在运行的结果不在本轮范围内。')
    if stage == 'cold':
        label = '隔离 cold' if history_mode == 'isolated' else '共享经验的首轮'
        boundary = ('没有前轮探索结果，公开资料与提供的 seed 可用；先建立有来源的基线。' if history_mode == 'isolated' else
                    '这是新 campaign，但可能已有同靶点经验；先核对历史的适用条件。没有历史时从提供的起点开始。')
    else:
        label = stage
        boundary = ('这是新 Agent 会话，保留前轮候选、结构、评价、笔记与草稿。'
                    '先读 scratch/previous-round-summary.md 和相关正式结果，核对未完成任务。'
                    '据已有证据决定继续一个有价值的改进目标、检验另一假设或停止；'
                    '不要重新执行没有新理由的失败路线，前人结论需要对应证据。')
    return base + f'''\n\n## 本轮条件\n\n- 阶段：{label}；预算 {seconds} 秒。{scope}\n- {boundary}\n- 独立任务可共享计算池并行；排队计入预算，不修改 worker/GPU 配置。\n- 外层在 Agent 退出时记录边界并取消未完成 Job；旧评价、旧 pass 和超预算返回不计本轮新增。\n'''


def chain_identity(model, manifest):
    target = model.get('target', manifest.get('target'))
    site = model.get('site', manifest.get('site'))
    if not target or not site:
        raise ValueError('Each chain requires an explicit target and site')
    return target, site


def write_handoff(lab):
    """Carry recorded facts; keep Agent interpretations available by explicit ID."""
    from lab.facts import Facts
    rows = Facts(lab).rows()
    examples = [r for verdict in ('pass', 'fail', 'incomplete')
                for r in [x for x in rows if x['verdict'] == verdict][-3:]]
    value = {'summary': summarize(lab),
             'examples': [{k: r[k] for k in ('candidate_id', 'structure_id', 'verdict', 'failed_rules',
                                            'metrics', 'input_issue')} for r in examples],
             'experiment_ids': [e.id for e in lab.list('experiment')],
             'note_ids': [n.id for n in lab.list('note')]}
    lines = [f'# {lab.campaign.target} 前轮事实', '',
             '已有结果不计为本轮新增。全部候选/结构/评价可通过 lab show results 查询；'
             '其他已授权的同靶点经验通过 lab show history 查询。', '',
             '实验结论和笔记是 Agent 原始解释，按需读取，不自动当作已验证事实继承。', '',
             '```json', json.dumps(value, ensure_ascii=False, indent=2), '```', '']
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


def run_chain(root, label, model, manifest, resume=False, launch_slots=None):
    directory = root / label
    directory.mkdir(exist_ok=True)
    campaign = (directory / 'campaign').resolve()
    target, site = chain_identity(model, manifest)
    lab = Lab.open(campaign) if resume else Lab.initialize(campaign, target, site, kind='experiment')
    seconds = manifest['round_seconds']
    base = (ROOT / 'docs/prompts/tasks/schema2-open-exploration-20261106.md').read_text()
    records = []
    if resume:
        write_handoff(lab)
    for index, stage in enumerate(manifest['rounds']):
        if STOP.is_set():break
        if launch_slots is not None and not launch_slots.wait():break
        phase_dir = directory / stage
        if resume and (phase_dir/'round.json').exists():
            previous = read_json(phase_dir/'round.json')
            if previous['status'] in {'completed','timeout'} and not previous.get('cancellation',{}).get('still_active'):
                records.append(previous)
                write_handoff(lab)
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
        task.write_text(task_text(base, stage, seconds, manifest.get('history_mode', 'shared')))
        before = snapshot(lab)
        write_json(phase_dir / 'before.json', before)
        if stage != 'cold':
            import shutil
            shutil.copyfile(campaign/'scratch/previous-round-summary.md',phase_dir/'inherited-history.md')
        existing = set((campaign / 'launches').glob('*')) if (campaign / 'launches').exists() else set()
        argv = [str(PYTHON), '-m','lab.launch','--root',str(campaign),'--target',target,
                '--site',site,'--kind','experiment','--task',str(task),
                '--harness','dsh','--model',model['model'],'--timeout-seconds',str(seconds),
                '--history-mode',manifest.get('history_mode','shared'),
                '--feedback', manifest.get('feedback', 'discovery'),
                '--compute-endpoint',manifest['pool']['local_endpoint'],
                '--compute-token-file',manifest['pool']['token_file'],
                '--resident-models',','.join(manifest['pool'].get('resident_models',[]))]
        if model.get('history_scope_file'):
            argv += ['--history-scope-file', model['history_scope_file']]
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
                      status=('interrupted' if STOP.is_set() else launches[0][1]['status']) if len(launches)==1 else 'launch_error')
        if len(launches) == 1:
            record['evaluation_boundary'] = lab.store.boundary()
        write_json(phase_dir/'round.json',record)
        cancellation=cancel_active(lab)
        write_json(phase_dir/'after.json',snapshot(lab))
        for session,launch in launches:
            if not cancellation['still_active']:cleanup_session(session,campaign)
        write_handoff(lab)
        record.update(finished_at=now(),cancellation=cancellation,after=str(phase_dir/'after.json'))
        write_json(phase_dir/'round.json',record)
        records.append(record)
        write_json(directory/'series.json',records)
        print(json.dumps({'model':label,'stage':stage,'status':record['status'],'summary':summarize(lab)}),flush=True)
        if cancellation['still_active'] or record['status']=='launch_error' or (process.returncode and not launches):
            raise RuntimeError(f'{label}/{stage} cannot advance safely: {record}')
    return records


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--models',help='Subset of model labels; used to resume an ended chain')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args();root=args.root.resolve();manifest=read_json(root/'manifest.json')
    manifest.setdefault('history_mode','shared')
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
                    prompt_sha256=file_hash(ROOT/'docs/prompts/prompt.md'))
    write_json(root/'manifest.json',manifest)
    signal.signal(signal.SIGTERM,lambda *_:STOP.set());signal.signal(signal.SIGINT,lambda *_:STOP.set())
    results={}
    launch_slots = LaunchSlots(manifest.get('launch_interval_seconds', 0))
    with ThreadPoolExecutor(max_workers=len(models)) as executor:
        futures={executor.submit(run_chain,root,label,model,manifest,args.resume,launch_slots):label for label,model in models.items()}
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
