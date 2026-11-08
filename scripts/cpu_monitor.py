"""Sample host CPU/memory counters and Kangti process CPU usage on selected hosts."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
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
sys.path.insert(0, str(ROOT / 'src'))
from kernel.config import load_config

PROBE = r'''
import json,os,time
from pathlib import Path
cpu=[int(v) for v in Path('/proc/stat').read_text().splitlines()[0].split()[1:9]]
mem={line.split(':')[0]:int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines() if len(line.split())>=2}
processes={}
for p in Path('/proc').iterdir():
 if not p.name.isdigit():continue
 try:
  command=(p/'cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace')
  if '/data/fenyiliu/kangti' not in command and ' -m lab.' not in command and ' -m compute.' not in command:continue
  if 'cpu_monitor' in command or 'for p in Path' in command:continue
  fields=(p/'stat').read_text().rsplit(')',1)[1].split()
  category='lab' if ' -m lab.' in command else 'compute' if ' -m compute.' in command else 'harness' if '/bin/dsh' in command else 'science' if '/assets/envs/' in command or '/src/tools.py' in command else 'other'
  processes[p.name+':'+fields[19]]={'ticks':int(fields[11])+int(fields[12]),'category':category}
 except (OSError,ValueError,IndexError):pass
print(json.dumps({'cpu':cpu,'logical_cpus':os.cpu_count(),'clock_ticks':os.sysconf('SC_CLK_TCK'),'processes':processes,'load':os.getloadavg(),'mem_total_kb':mem['MemTotal'],'mem_available_kb':mem['MemAvailable'],'time':time.time()}))
'''


def derive(previous, current):
    if previous is None:
        return {}
    diff = [b-a for a,b in zip(previous['cpu'],current['cpu'])]
    total = sum(diff)
    if total <= 0:
        return {}
    seconds=current['time']-previous['time']
    process_seconds={}
    for identity, proc in current['processes'].items():
        old=previous['processes'].get(identity)
        if not old:continue
        delta=max(0,proc['ticks']-old['ticks'])/current['clock_ticks']
        process_seconds[proc['category']]=process_seconds.get(proc['category'],0)+delta
    return {'cpu_busy_pct':round(100*(total-diff[3]-diff[4])/total,3),
            'cpu_iowait_pct':round(100*diff[4]/total,3),
            'kangti_cpu_cores':{k:round(v/seconds,3) for k,v in process_seconds.items()} if seconds>0 else {}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--hosts',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--interval',type=float,default=5)
    args=p.parse_args()
    hosts={h['name']:h for h in load_config()['hosts']}
    selected=[hosts[n] for n in args.hosts.split(',')]
    stop=threading.Event();lock=threading.Lock()
    signal.signal(signal.SIGTERM,lambda *_:stop.set());signal.signal(signal.SIGINT,lambda *_:stop.set())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    def sample(host):
        previous=None
        with args.output.open('a') as out:
            while not stop.is_set():
                started=time.monotonic()
                try:
                    command=[sys.executable,'-c',PROBE] if host['name']==socket.gethostname() else ['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8',host['ip'],'python3','-']
                    result=subprocess.run(command,input=PROBE if host['name']!=socket.gethostname() else None,
                                          capture_output=True,text=True,timeout=20,check=True)
                    current=json.loads(result.stdout)
                    row={'at':datetime.now(timezone.utc).isoformat(),'host':host['name'],
                         **{k:current[k] for k in ['logical_cpus','load','mem_total_kb','mem_available_kb']},
                         **derive(previous,current)}
                    previous=current
                except Exception as exc:
                    row={'at':datetime.now(timezone.utc).isoformat(),'host':host['name'],'error':str(exc)}
                with lock:out.write(json.dumps(row)+'\n');out.flush()
                stop.wait(max(.1,args.interval-(time.monotonic()-started)))
    with ThreadPoolExecutor(max_workers=len(selected)) as ex:
        list(ex.map(sample,selected))


if __name__=='__main__':
    main()
