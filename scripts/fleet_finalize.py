"""Finalize a manifest-owned fleet after every session and scientific job is terminal.

Never stops unrelated resources. Persist final measurements before releasing this
fleet's worker registrations and controller; cold/warm campaigns are not migrated.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import signal
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts'))
from lab import Lab
from lab.jobs import Jobs
from gpu_pool import stop_worker
from kernel.pool import ComputeClient
from kernel.utils import read_json,write_json,now


def owned_process_stop(pid, marker, root):
    try:
        command=Path(f'/proc/{pid}/cmdline').read_bytes()
        if marker.encode() in command and str(root).encode() in command:
            os.kill(pid,signal.SIGTERM)
            return True
    except (FileNotFoundError,ProcessLookupError):pass
    return False


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--report-python',type=Path,required=True)
    args=p.parse_args();root=args.root.resolve();manifest=read_json(root/'manifest.json')
    series = 'rounds' in manifest
    labels = list(manifest['models']) if series else [e['target'] for e in manifest['targets']]
    while True:
        states=[]
        for label in labels:
            path=root/label/('chain-result.json' if series else 'session.json')
            states.append(read_json(path)['status'] if path.exists() else 'not_started')
        if all(s not in {'running','starting','not_started'} for s in states):
            active=[]
            for label in labels:
                campaign=root/label/'campaign'
                if (campaign/'lab.json').exists():active.extend(j.id for j in Jobs(Lab.open(campaign)).list() if j.execution in {'queued','running'})
            if not active:break
        time.sleep(20)
    pool=manifest['pool'];client=ComputeClient(pool['local_endpoint'],Path(pool['token_file']).read_text().strip())
    status=client.status()
    # Lab cancellation can become terminal just before a remote worker posts
    # its completion. Allow that cooperative shutdown to reach the controller.
    deadline=time.monotonic()+60
    cancelled = []
    for job in read_json(root/'infrastructure/controller/events.state.json')['jobs'].values():
        if job['status'] in {'queued','running'}:
            client.call('/v1/jobs/cancel', {'id':job['id']})
            cancelled.append(job['id'])
    while (status['jobs'].get('running',0) or status['jobs'].get('queued',0)) and time.monotonic()<deadline:
        time.sleep(2)
        status=client.status()
    if status['jobs'].get('running',0) or status['jobs'].get('queued',0):
        raise RuntimeError('Pool still has active work; refusing automatic teardown')
    write_json(root/'pool-final.json',status)
    write_json(root/'pool-drain.json', {'cancel_requested':cancelled, 'still_active':[], 'at':now()})
    processes=read_json(root/'processes.json')
    for name,marker in [('gpu','gpu_pool_monitor.py'),('cpu','cpu_monitor.py'),('compute','compute_monitor.py'),
                        ('observer','exploration_report.py' if series else 'fleet_observe.py')]:
        if processes.get(name):owned_process_stop(processes[name],marker,root)
    report_script = 'exploration_report.py' if series else 'fleet_observe.py'
    subprocess.run([str(args.report_python),str(ROOT/'scripts'/report_script),'--root',str(root)],cwd=ROOT,check=True)
    records=[p for p in (root/'infrastructure/workers').glob('GPU*.json') if '-stopped-' not in p.name and read_json(p).get('status')!='stopped']
    def stop(path):
        stop_worker(argparse.Namespace(record=path));return str(path)
    with ThreadPoolExecutor(max_workers=8) as ex:stopped=list(ex.map(stop,records))
    owned_process_stop(pool['controller_pid'],'compute.controller',root)
    write_json(root/'finalized.json',{'at':now(),'stopped_workers':stopped,'session_states':states,'active_jobs':[]})


if __name__=='__main__':main()
