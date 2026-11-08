"""Own one staggered multi-target series, its shared GPU pool and final cleanup.

The selected workers must have passed the owner's CUDA probe. Scientific route
selection remains with each Agent; this script only manages execution resources.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'),str(ROOT/'scripts')]
from lab import Lab
from lab.history import configure
from kernel.pool import ComputeClient
from gpu_pool import start_worker, stop_worker, host_spec, remote, COMPUTE_IMAGE
from discovery_pilot import drain_pool, tree_identity
from exploration_series import cancel_active
from kernel.utils import now, read_json, write_json, file_hash

PYTHON = ROOT/'assets/envs/biology/bin/python'
STOP = threading.Event()
TARGETS = ['il4ra','cep164-ntd','bcma','arc-nl','cxcl13','isg15','klrk1','gsn','cfl1','dcx']


def spawn(root, name, argv, env):
    with (root/f'{name}.log').open('w') as output:
        return subprocess.Popen(argv,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,
                                stdout=output,stderr=subprocess.STDOUT,start_new_session=True)


def stop(process, timeout=30):
    if process is not None and process.poll() is None:
        process.terminate()
        try:process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            process.kill();process.wait(timeout=10)


def setup_manifest(root, workers, seconds, interval, endpoint, controller_pid):
    models = {}
    for target in TARGETS:
        campaign = root/target/'campaign'
        lab = Lab.initialize(campaign,target,target+'-vhh-exploration',kind='experiment')
        scope = configure(lab,'shared')
        path = root/target/'history-scope.json'
        write_json(path,scope)
        models[target] = {'model':'qwen3.8-flash','target':target,'site':lab.campaign.site,
                          'history_scope_file':str(path),'history_sha256':file_hash(path)}
    value = {'created_at':now(),'models':models,'rounds':['cold','warm1','warm2'],
             'round_seconds':seconds,'history_mode':'shared','feedback':'discovery',
             'parallel_evaluations':2,'launch_interval_seconds':interval,'telemetry_interval_seconds':5,
             'purpose':'Real multi-target exploration using user research guide and native DSH skills; descriptive run, not an isolated prompt ablation.',
             'pool':{'endpoint':endpoint,'local_endpoint':endpoint,'token_file':str(root/'infrastructure/controller/token'),
                     'controller_pid':controller_pid,'workers':workers,'resident_models':[]},
             'code_identity':tree_identity(),
             'code_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
             'prompt_sha256':file_hash(ROOT/'docs/prompts/prompt.md'),
             'skills':{str(p.relative_to(ROOT/'docs/prompts/skills')):file_hash(p)
                       for p in sorted((ROOT/'docs/prompts/skills').rglob('SKILL.md'))}}
    write_json(root/'manifest.json',value)
    return value


def selected_workers(probes):
    candidates = sorted({(x['host'],x['gpu']) for x in probes if x['returncode']==0})
    health = {}
    for name in sorted({h for h,_ in candidates}):
        host = host_spec(name)
        command = ['nvidia-smi','--query-gpu=index,memory.free,utilization.gpu','--format=csv,noheader,nounits']
        p = (subprocess.run(command,capture_output=True,text=True,timeout=15)
             if name==socket.gethostname() else remote(host['ip'],command,timeout=20))
        if p.returncode:raise RuntimeError(f'GPU survey failed on {name}: {p.stderr[:200]}')
        for line in p.stdout.splitlines():
            i,free,util=map(int,line.split(','));health[name,i]={'free_mb':free,'utilization':util}
    selected = [{'host':h,'gpu':i,'health':health[h,i]} for h,i in candidates
                if (h,i) in health and health[h,i]['free_mb']>=20000 and health[h,i]['utilization']<=5]
    if not selected:raise RuntimeError('No verified idle GPU remains')
    return selected


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--verified-gpus',type=Path,required=True)
    p.add_argument('--seconds',type=int,default=7200)
    p.add_argument('--interval',type=int,default=120)
    args=p.parse_args();root=args.root.resolve()
    if root.exists():raise ValueError('Use a new run directory')
    dirty=subprocess.check_output(['git','diff','HEAD','--','src','scripts','docs/prompts','config.toml','containers','assets/manifests'],cwd=ROOT,text=True)
    if dirty:raise RuntimeError('Commit runtime and prompt changes before starting')
    root.mkdir(parents=True)
    signal.signal(signal.SIGTERM,lambda *_:STOP.set());signal.signal(signal.SIGINT,lambda *_:STOP.set())
    env=os.environ|{'PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':str(ROOT/'src')}
    controller=series=finalizer=None;children={};client=None
    pool_dir=root/'infrastructure/controller';pool_dir.mkdir(parents=True)
    workers_dir=root/'infrastructure/workers';workers_dir.mkdir()
    try:
        workers=selected_workers(read_json(args.verified_gpus))
        write_json(root/'gpu-selection.json',{'at':now(),'selected':workers,'probes':read_json(args.verified_gpus)})
        with socket.socket() as sock:
            sock.bind(('0.0.0.0',0));port=sock.getsockname()[1]
        controller=spawn(root,'controller',[str(PYTHON),'-m','compute.controller','--host','0.0.0.0',
                         '--port',str(port),'--workspace',str(pool_dir)],env)
        deadline=time.monotonic()+30
        while not (pool_dir/'controller.json').exists():
            if controller.poll() is not None or time.monotonic()>deadline:raise RuntimeError('Controller startup failed')
            STOP.wait(.2)
        endpoint=f'http://10.1.0.119:{port}'
        client=ComputeClient(endpoint,(pool_dir/'token').read_text().strip())
        manifest=setup_manifest(root,workers,args.seconds,args.interval,endpoint,controller.pid)
        by_host=defaultdict(list)
        for worker in workers:by_host[worker['host']].append(worker)
        def start_host(items):
            for w in items:
                if STOP.is_set():raise InterruptedError('Stopped during pool startup')
                start_worker(argparse.Namespace(host=w['host'],gpu=w['gpu'],endpoint=endpoint,
                    token_file=pool_dir/'token',workers_dir=workers_dir,run_name=root.name,
                    capability=[],resident=None,share_group=None,instance=None))
        with ThreadPoolExecutor(max_workers=len(by_host)) as ex:list(ex.map(start_host,by_host.values()))
        deadline=time.monotonic()+75
        while True:
            status=client.status()
            registered={(w['host'],w['gpu_index']) for w in status['workers'] if w['state']!='offline'}
            if {(w['host'],w['gpu']) for w in workers}<=registered:break
            if STOP.is_set() or time.monotonic()>deadline:raise RuntimeError('Not every worker registered')
            STOP.wait(1)
        write_json(root/'pool-ready.json',{'at':now(),**status})
        for name,argv in {
            'gpu':[str(PYTHON),str(ROOT/'scripts/gpu_pool_monitor.py'),'--hosts',','.join(by_host),'--interval','5','--output',str(root/'gpu-monitor.jsonl')],
            'cpu':[str(PYTHON),str(ROOT/'scripts/cpu_monitor.py'),'--hosts',','.join(by_host),'--interval','10','--output',str(root/'cpu-monitor.jsonl')],
            'compute':[str(PYTHON),str(ROOT/'scripts/compute_monitor.py'),'--manifest',str(root/'manifest.json'),'--interval','5','--output',str(root/'compute-monitor.jsonl')],
            'observer':[str(PYTHON),str(ROOT/'scripts/exploration_report.py'),'--root',str(root),'--watch'],
        }.items():children[name]=spawn(root,name,argv,env)
        series=spawn(root,'series',[str(PYTHON),'-u',str(ROOT/'scripts/exploration_series.py'),'--root',str(root),'--resume'],env)
        processes={name:proc.pid for name,proc in children.items()}|{'series':series.pid,'supervisor':os.getpid()}
        write_json(root/'processes.json',processes)
        finalizer=spawn(root,'finalizer',[str(PYTHON),'-u',str(ROOT/'scripts/fleet_finalize.py'),'--root',str(root),'--report-python',str(PYTHON)],env)
        while series.poll() is None:
            if STOP.wait(5):
                stop(series,120)
                raise InterruptedError('User stopped exploration')
        if any(not (root/label/'chain-result.json').exists() for label in manifest['models']):
            raise RuntimeError('Series exited without a terminal record for every chain; see series.log')
        while finalizer.poll() is None:
            if STOP.wait(5):raise InterruptedError('User stopped finalization')
        if finalizer.returncode:raise RuntimeError('Finalization failed; see finalizer.log')
        after=tree_identity()
        write_json(root/'run-complete.json',{'at':now(),'series_returncode':series.returncode,
                   'code_unchanged':manifest['code_identity']==after,'code_identity_at_exit':after,
                   'finalized':read_json(root/'finalized.json')})
    except BaseException as exc:
        write_json(root/'supervisor-error.json',{'at':now(),'error':f'{type(exc).__name__}: {exc}'})
        stop(series,120);stop(finalizer)
        for campaign in root.glob('*/campaign'):
            if (campaign/'lab.json').exists():cancel_active(Lab.open(campaign))
        if client is not None:
            write_json(root/'pool-drain.json',drain_pool(client,pool_dir/'events.state.json',timeout=60))
        raise
    finally:
        for proc in children.values():stop(proc)
        for record in workers_dir.glob('GPU*.json'):
            if read_json(record).get('status')!='stopped':
                try:stop_worker(argparse.Namespace(record=record))
                except Exception as exc:print('worker cleanup:',str(exc),flush=True)
        stop(controller)


if __name__=='__main__':main()
