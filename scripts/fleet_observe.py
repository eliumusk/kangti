"""Read-only observation of a multi-target fleet: throughput, discovery and GPU duty.

Discovery is a within-run descriptive measure: exclude the provided seed and
sequences first introduced by external import. Effective count is the existing
sequence-distance participation ratio, not a wet-lab or global novelty claim.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import signal
import sys
import threading
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts'))
from lab import Lab
from lab.domain import Candidate, CandidateSet, Evaluation, Job, Prediction, Measurement
from lab.diversity import effective_sequences
from kernel.utils import read_json, write_json, now
from exploration_report import timestamp, utilization, load_jsonl, transcript


def scientific_counts(lab):
    state=lab.store.read()
    candidates={x.id:x for x in state.values() if isinstance(x,Candidate)}
    evaluations=[x for x in state.values() if isinstance(x,Evaluation)]
    known={e.candidate_id for e in evaluations if e.verdict in {'pass','fail'}}
    passed={e.candidate_id for e in evaluations if e.verdict=='pass'}
    incomplete={e.candidate_id for e in evaluations if e.verdict=='incomplete'}
    seed=lab.seed()['candidate_id']
    first_origin={seed:'provided_seed'}
    sets=sorted((x for x in state.values() if isinstance(x,CandidateSet)),key=lambda x:(x.created_at,x.id))
    for batch in sets:
        for item in batch.items:
            origin = batch.method
            # The import API labels an explicitly parented sequence as modified.
            # Importing a known antibody and submitting a derived mutant are
            # different origins, even though both use the import command.
            if origin == 'imported' and item.get('parent_ids') and (item.get('source') or batch.source).get('category') == 'modified':
                origin = 'modified'
            first_origin.setdefault(item['candidate_id'],origin)
    eligible={cid for cid in known if first_origin.get(cid) not in {'provided_seed','seed','imported','prepare'} and first_origin.get(cid) is not None}
    new_pass=passed & eligible
    effective=effective_sequences([candidates[cid].sequence for cid in new_pass])
    jobs=[x for x in state.values() if isinstance(x,Job)]
    return {'unique_evaluated':len(known),'unique_pass':len(passed),'pass_rate':len(passed)/len(known) if known else None,
            'evaluation_records':len(evaluations),'new_unique_evaluated':len(eligible),'new_unique_pass':len(new_pass),
            'incomplete_only_candidates':len(incomplete-known),
            'evaluation_verdict_counts':dict(Counter(e.verdict for e in evaluations)),
            'new_pass_rate':len(new_pass)/len(eligible) if eligible else None,
            'effective_new_pass':effective,'effective_discovery_rate':effective/len(eligible) if eligible else None,
            'errors':dict(Counter((j.error or {}).get('kind') for j in jobs if j.error)),
            'execution':dict(Counter(j.execution for j in jobs)),
            'operations':dict(Counter(j.request['operation'] for j in jobs)),
            'pass_origin_counts':dict(Counter(first_origin.get(cid,'unknown') for cid in passed)),
            'definition':'effective discovery rate = distance-kernel effective new pass count / newly generated or modified sequences with complete evaluation; not global novelty'}


def collect(root, telemetry=False):
    manifest=read_json(root/'manifest.json');sessions=[]
    for entry in manifest['targets']:
        directory=root/entry['target'];record=directory/'session.json'
        if not record.exists():
            sessions.append(entry|{'status':'not_started'});continue
        status=read_json(record)
        lab=Lab.open(directory/'campaign')
        item=entry|{k:status.get(k) for k in ['status','started_at','finished_at','stop_reason']}|scientific_counts(lab)
        if telemetry:
            paths=list((directory/'campaign/launches').glob('*/dsh-home/sessions/*/*/session.v4.jsonl*'))
            calls=transcript(paths)
            item['tools']={k:v for k,v in calls.items() if k!='commands'}
        sessions.append(item)
    result={'at':now(),'sessions':sessions,'status_counts':dict(Counter(s['status'] for s in sessions))}
    start=timestamp(manifest['started_at']);end=datetime.now(timezone.utc).timestamp()
    allocated={(w['host'],w['gpu']) for w in manifest['pool']['workers']}
    samples=[r for r in load_jsonl(root/'gpu-monitor.jsonl') if (r.get('host'),r.get('gpu')) in allocated]
    gpu=utilization(samples,start,end);weight=sum(r['observed_seconds'] for r in gpu)
    result['gpu']={'devices':gpu,'mean_utilization_pct':sum((r['mean_utilization_pct'] or 0)*r['observed_seconds'] for r in gpu)/weight if weight else None,
                   'busy_fraction':sum(r['busy_seconds'] for r in gpu)/weight if weight else None,
                   'device_hours':weight/3600,'start':start,'end':end}
    recent=utilization(samples,max(start,end-600),end)
    weight=sum(r['observed_seconds'] for r in recent)
    result['gpu_last_10min']={'mean_utilization_pct':sum((r['mean_utilization_pct'] or 0)*r['observed_seconds'] for r in recent)/weight if weight else None,
                              'busy_fraction':sum(r['busy_seconds'] for r in recent)/weight if weight else None}
    return result


def plots(root, report):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    manifest=read_json(root/'manifest.json');start=report['gpu']['start'];end=report['gpu']['end']
    devices=sorted((w['host'],w['gpu']) for w in manifest['pool']['workers']);index={d:i for i,d in enumerate(devices)}
    bins=max(1,int((end-start)//60)+1);sums=np.zeros((len(devices),bins));counts=np.zeros_like(sums)
    for r in load_jsonl(root/'gpu-monitor.jsonl'):
        key=(r.get('host'),r.get('gpu'))
        if key not in index or 'utilization' not in r:continue
        bucket=int((timestamp(r['at'])-start)//60)
        if 0<=bucket<bins:sums[index[key],bucket]+=r['utilization'];counts[index[key],bucket]+=1
    values=np.divide(sums,counts,out=np.full_like(sums,np.nan),where=counts>0)
    fig,ax=plt.subplots(figsize=(13,6),constrained_layout=True)
    im=ax.imshow(values,aspect='auto',vmin=0,vmax=100,cmap='viridis',interpolation='nearest',extent=[0,bins,len(devices)-.5,-.5])
    ax.set_yticks(range(len(devices)),[f"{h.replace('GPU-node','node')} / GPU {g}" for h,g in devices])
    ax.set_xlabel('Minutes since fleet start');ax.set_title('Qwen multi-target fleet: per-GPU utilization (1-minute means)')
    fig.colorbar(im,ax=ax,label='GPU utilization (%)');fig.savefig(root/'gpu-utilization.png',dpi=160);plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--watch',action='store_true')
    args=p.parse_args();root=args.root.resolve();stop=threading.Event()
    signal.signal(signal.SIGTERM,lambda *_:stop.set());signal.signal(signal.SIGINT,lambda *_:stop.set())
    while not stop.is_set():
        report=collect(root)
        terminal=all(s['status'] not in {'running','starting','not_started'} for s in report['sessions'])
        if terminal or not args.watch:report=collect(root,telemetry=True)
        write_json(root/'fleet-observation.json',report)
        plots(root,report)
        print(json.dumps({'at':report['at'],'status':report['status_counts'],'gpu':report['gpu_last_10min']}),flush=True)
        if terminal or not args.watch:break
        stop.wait(60)


if __name__=='__main__':main()
