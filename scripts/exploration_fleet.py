"""Launch a fixed target/site panel concurrently through the trusted Lab launcher.

The manifest pins inputs, prompt, model and shared pool. This is an execution
supervisor, not an agent strategy or an automatic candidate selector.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
sys.path.insert(0, str(ROOT/'scripts'))
from lab import Lab
from lab.jobs import Jobs
from exploration_series import cancel_active, cleanup_session, snapshot
from kernel.utils import now, read_json, write_json, file_hash

STOP = threading.Event()


def run_one(root, entry, manifest, sequence, retry_empty=False):
    directory = root/entry['target']
    directory.mkdir(exist_ok=True)
    status_path = directory/'session.json'
    campaign = directory/'campaign'
    if status_path.exists():
        previous=read_json(status_path)
        if not retry_empty or previous['status'] not in {'completed','no_activity','launch_error'}:
            raise ValueError(f"Session already exists: {directory}; inspect it before retrying")
        lab=Lab.open(campaign)
        if lab.list('job') or lab.list('experiment') or lab.list('evaluation'):
            raise ValueError('Empty-start retry requires no scientific activity')
        pid=previous.get('launcher_pid')
        if pid and Path(f'/proc/{pid}/cmdline').exists() and b'lab.launch' in Path(f'/proc/{pid}/cmdline').read_bytes():
            raise ValueError('Previous launcher is still live')
        archive=directory/'attempts'/str(time.time_ns())
        archive.mkdir(parents=True)
        for name in ('session.json','before.json','live.json','at-agent-exit.json','after.json','launcher.log','task.md'):
            if (directory/name).exists():(directory/name).rename(archive/name)
    else:
        lab = Lab.initialize(campaign, entry['target'], entry['site'], kind='experiment')
    existing_sessions=set((campaign/'launches').glob('*')) if (campaign/'launches').exists() else set()
    task = directory/'task.md'
    task.write_text((ROOT/manifest['task']).read_text() + '''\n\n## 本次并发探索\n
你独立负责本 campaign 的抗原与位点。公共资料和当前任务提供的 seed 可用；不读取其他靶点会话的在线结论。
共享池会排队，排队不是工具失败。可以同时提交多个有独立科学目的的假设，但不重复计算以制造忙碌。
先读取 summary 中的 seed 对象 ID。新会话默认紧凑 JSON；完整原始对象用 --format json，状态表用 --format table。
多个任务用 lab job wait-many <id> <id> --mode any --timeout 600 等待任一完成，再处理有反馈的路线；返回 cursor 可用于下次等待，避免重复接收旧结果。
科学判断、选方法、父代、位点、分析脚本和停止时机由你决定。仅剩序列的候选先按其 source_structure_id 构建结构。
每轮选择要由实际证据驱动；上游计算内部失败不是科学淘汰，读取 execution_evidence 后决定重试或换方法。
''')
    write_json(directory/'before.json', snapshot(lab))
    env = os.environ | {'PYTHONPATH':str(ROOT/'src'), 'PYTHONDONTWRITEBYTECODE':'1',
                        'KANGTI_LAB_PARALLEL_EVALUATIONS':str(manifest.get('parallel_evaluations',2))}
    argv = [str(ROOT/'assets/envs/biology/bin/python'),'-m','lab.launch','--root',str(campaign),
            '--target',entry['target'],'--site',entry['site'],'--task',str(task),'--harness','dsh',
            '--model',manifest['model'],'--timeout-seconds',str(manifest['seconds']),
            '--history-mode',manifest.get('history_mode','shared'),
            '--compute-endpoint',manifest['pool']['local_endpoint'],
            '--compute-token-file',manifest['pool']['token_file']]
    # A bounded stagger reduces simultaneous provider initialization bursts. All
    # selected sessions may remain active; this does not serialize exploration.
    if STOP.wait(sequence * manifest.get('stagger_seconds',2)):
        return {'status':'not_started','target':entry['target']}
    record = {'target':entry['target'],'site':entry['site'],'status':'starting','started_at':now(),
              'seconds':manifest['seconds'],'model':manifest['model'], 'task_sha256':file_hash(task),
              'contract_sha256':lab.campaign.contract_sha256}
    write_json(status_path,record)
    with (directory/'launcher.log').open('w') as log:
        process = subprocess.Popen(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,
                                   stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        record.update(launcher_pid=process.pid,status='running');write_json(status_path,record)
        deadline=time.monotonic()+manifest['seconds']+180
        while process.poll() is None:
            write_json(directory/'live.json',snapshot(lab))
            if STOP.is_set() or time.monotonic()>=deadline:
                for p in (campaign/'launches').glob('*/launch.json'):
                    launch=read_json(p)
                    if launch.get('container') and launch['status']=='running':
                        subprocess.run(['docker','stop','--time','10',launch['container']],capture_output=True,timeout=25)
                process.terminate()
                try:process.wait(timeout=20)
                except subprocess.TimeoutExpired:process.kill();process.wait()
                record['stop_reason']='user_requested' if STOP.is_set() else 'supervisor_deadline'
                break
            STOP.wait(20)
    write_json(directory/'at-agent-exit.json',snapshot(lab))
    sessions=[p.parent for p in (campaign/'launches').glob('*/launch.json') if p.parent not in existing_sessions]
    record.update(returncode=process.returncode, agent_exited_at=now(),
                  status='interrupted' if record.get('stop_reason') else read_json(sessions[-1]/'launch.json')['status'] if sessions else 'launch_error')
    if record['status']=='completed' and not lab.list('job') and not lab.list('experiment'):
        record['status']='no_activity'
    write_json(status_path,record)
    record['cancellation']=cancel_active(lab)
    write_json(directory/'after.json',snapshot(lab))
    if not record['cancellation']['still_active']:
        for session in sessions:cleanup_session(session,campaign)
    record['finished_at']=now();write_json(status_path,record)
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--only',help='Comma-separated target subset')
    parser.add_argument('--retry-empty',action='store_true',help='Retry verified terminal sessions with no scientific activity')
    args=parser.parse_args();root=args.root.resolve();manifest=read_json(root/'manifest.json')
    manifest.setdefault('history_mode','shared')
    # Maintenance owns runtime repair. Refuse a new fleet before any Agent is
    # launched if the pinned generator environment has drifted.
    checked=subprocess.run([str(ROOT/'assets/envs/germinal/bin/python'),
                            str(ROOT/'src/lab/tools/germinal_runtime.py'),'--check-packages'],
                           capture_output=True,text=True,timeout=30)
    write_json(root/'runtime-preflight.json',{'at':now(),'returncode':checked.returncode,
               'stdout':checked.stdout,'stderr':checked.stderr})
    if checked.returncode:
        raise RuntimeError('Germinal runtime is not ready; repair it before launching scientific Agents. See runtime-preflight.json')
    entries=[e for e in manifest['targets'] if not args.only or e['target'] in args.only.split(',')]
    if not entries:raise ValueError('No selected targets')
    if len({x['target'] for x in entries})!=len(entries):raise ValueError('Each session needs a distinct antigen')
    signal.signal(signal.SIGTERM,lambda *_:STOP.set());signal.signal(signal.SIGINT,lambda *_:STOP.set())
    if not args.retry_empty:
        manifest.update(started_at=now(),code_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                        prompt_sha256=file_hash(ROOT/'docs/prompts/prompt.md'))
        write_json(root/'manifest.json',manifest)
    results=[]
    with ThreadPoolExecutor(max_workers=len(entries)) as pool:
        futures={pool.submit(run_one,root,e,manifest,i,args.retry_empty):e for i,e in enumerate(entries)}
        for future in as_completed(futures):
            entry=futures[future]
            try:result=future.result()
            except Exception as exc:result={'target':entry['target'],'status':'supervisor_error','error':str(exc)}
            results.append(result)
            if not args.retry_empty:write_json(root/'results.json',results)
            print(result['target'],result['status'],flush=True)
    filename='retry-finished-'+str(time.time_ns())+'.json' if args.retry_empty else 'finished.json'
    write_json(root/filename,{'at':now(),'sessions':results})
    return 0 if all(x['status']=='completed' for x in results) else 1


if __name__=='__main__':raise SystemExit(main())
