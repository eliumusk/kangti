"""Persist timestamped shared-pool queue and worker telemetry for workload analysis."""
import argparse
from pathlib import Path
import signal
import sys
import threading

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from kernel.pool import ComputeClient
from kernel.utils import read_json, now
import json


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--interval',type=float,default=2)
    args=parser.parse_args()
    if args.interval<=0:parser.error('interval must be positive')
    pool=read_json(args.manifest)['pool']
    client=ComputeClient(pool['local_endpoint'],Path(pool['token_file']).read_text().strip())
    stop=threading.Event()
    signal.signal(signal.SIGTERM,lambda *_:stop.set());signal.signal(signal.SIGINT,lambda *_:stop.set())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('a') as out:
        while not stop.is_set():
            try:value={'at':now(),**client.status()}
            except Exception as exc:value={'at':now(),'error':str(exc)}
            out.write(json.dumps(value)+'\n');out.flush();stop.wait(args.interval)


if __name__=='__main__':main()
