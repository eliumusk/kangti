"""Curated representatives and specific checks; does not change V4 or rank by a new reward."""
from pathlib import Path
import csv
import hashlib
import importlib.util
import json

import numpy as np
from Bio.PDB import PDBParser, MMCIFParser, Superimposer
from scipy.spatial.distance import cdist
from lab import Lab

ROOT=Path(__file__).resolve().parents[3]
RUN=ROOT/'runs/20261108-vhh-skills-fleet-001'
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('quality_analysis',OUT/'analyze.py')
review=importlib.util.module_from_spec(spec);spec.loader.exec_module(review)

SELECTED=[
 ('GSN-A','cand-ad415e5c473890fd1dbff541','优先复核','指标有余量、无额外 Cys/CDR 糖基化基序；GSN D187N 构建体、框架改造需注意'),
 ('GSN-B','cand-000a986a24d73b9bac889056','旁证代表','已有 Mol-1 旁证；与 GSN-A 为近邻，不计为第二独立家族'),
 ('ARC-A','cand-f7ddc51ac7b6f1f0b4b1dd90','优先复核','124 aa 分支，置信度、形状和疏水性较均衡，无所查 CDR 基序或额外 Cys'),
 ('ARC-B','cand-ecc83ac154f27e67dbde495c','优先复核','126 aa 分支，CDR 组合不同，表面疏水性较低；不是已证实的新结合模式'),
 ('CEP-A','cand-066899ba30e4f2205919d631','优化代表','保留 seed 框架，计算界面改善，适合与 seed 比较局部优化价值'),
 ('CEP-B','cand-1ca0d311fc01de1bb9040ff9','框架备选','更换框架背景且表面疏水性较低，但设计/预测坐标差较大'),
 ('IL4RA-A','cand-0213f3c606ec77d741cceeea','优先复核','较好界面指标；保留 seed 的非经典 Cys 对，需确认二硫键和真实抗原环境'),
 ('IL4RA-B','cand-4aceec33605271b4a6170f03','属性对照','无非经典 Cys 对且无 CDR 糖基化基序；指标弱于 A，用于比较结构/表达取舍'),
 ('DCX-A','cand-1109869c37aca0172a86e7f2','保留小面板','有 Mol-1 旁证，但 AF3 ipSAE 距现行门槛余量小；作为早期命中复核'),
 ('BCMA-A','cand-59fbe851119f2d8a76c75b2c','新起点重点复核','BoltzGen 新长度/框架和不同预测姿态；ipTM/sc_rmsd 余量小且含 CDR3 NST'),
 ('CXCL13-A','cand-a77904c07844d80fd4192bbc','暂列探索备选','CDR 接触占比压线，ipSAE 余量小；手工 prepare 缺正式父代，需补齐输入记录'),
 ('ISG15-A','cand-9ea08e5c7ea2ce3292cf0b5c','低优先级代表','无所查基序风险，但多项界面指标未优于 seed；尚无明确改进理由'),
]


def sample_local_pose(row):
    samples=row['af3_sample_consistency']['samples']
    models=[MMCIFParser(QUIET=True,auth_chains=False,auth_residues=False).get_structure('s',s['path'])[0] for s in samples]
    ref=models[1];target_res=list(ref['A']);binder_atoms=[a.coord for a in ref['B'].get_atoms() if a.element not in ('H','D')]
    epitope=[i for i,r in enumerate(target_res) if cdist([a.coord for a in r if a.element not in ('H','D')],binder_atoms).min()<5]
    rot,trans=review.geom.fit(np.array([list(models[0]['A'])[i]['CA'].coord for i in epitope]),
                             np.array([list(models[1]['A'])[i]['CA'].coord for i in epitope]))
    first=np.array([r['CA'].coord for r in models[0]['B']]);second=np.array([r['CA'].coord for r in models[1]['B']])
    return {'interface_target_residues':len(epitope),'binder_ca_rmsd_after_sample1_interface_target_fit':review.geom.rmsd(first@rot+trans,second)}


def sulfur_distances(row):
    numbering=json.loads(Path(row['numbering_path']).read_text())
    imgt=review.numbered_residues(numbering)
    extra={str(k[0])+k[1].strip():i+1 for k,(i,aa) in imgt.items() if aa=='C' and k[0] not in (23,104)}
    model=PDBParser(QUIET=True).get_structure('p',row['prediction_path'])[0]['B']
    result=[]
    for name,pos in extra.items():
        other=[(r.id[1],float(np.linalg.norm(model[pos]['SG'].coord-r['SG'].coord))) for r in model if r.id[1]!=pos and 'SG' in r]
        other_pos,distance=min(other,key=lambda x:x[1])
        result.append({'imgt':name,'position':pos,'nearest_sulfur_residue':other_pos,'distance_A':distance})
    return result


def main():
    data=json.loads((RUN/'candidate-quality-analysis.json').read_text());rows=data['candidates'];out=[]
    for name,cid,priority,why in SELECTED:
        row=next(r for r in rows if r['candidate_id']==cid)
        entry={'label':name,'priority':priority,'reason':why,**row,
               'local_sample_pose':sample_local_pose(row),'noncanonical_cys_geometry':sulfur_distances(row)}
        # Verify original target-aligned RMSD with an independent Biopython implementation.
        lab=Lab.open(RUN/row['target']/'campaign');seed=lab.get(lab.seed()['structure_id'])
        parser=PDBParser(QUIET=True)
        reference=parser.get_structure('r',str(lab.workspace.path(seed.path)))[0]
        predicted=parser.get_structure('p',row['prediction_path'])[0]
        aligner=Superimposer();aligner.set_atoms([r['CA'] for r in reference['A']],[r['CA'] for r in predicted['A']])
        n=json.loads(Path(row['numbering_path']).read_text())
        source=data['targets'][row['target']]['seed_numbering_source']
        if source.startswith('inspect:'):
            job_id=source.split(':',1)[1]
            job=lab.store.read().get(job_id)
            if job is None:
                discovery=review.Discovery(lab)
                job=next(cat.state[job_id] for cat in discovery.history if job_id in cat.state)
            sn=next(i['numbering'] for i in job.result['items'] if i.get('candidate_id')==data['targets'][row['target']]['seed_id'])
        else:sn=json.loads(Path(source).read_text())
        a,b=review.numbered_residues(n),review.numbered_residues(sn);common=sorted(a.keys()&b.keys())
        pa=np.array([list(predicted['B'])[a[k][0]]['CA'].coord for k in common]);pb=np.array([list(reference['B'])[b[k][0]]['CA'].coord for k in common])
        rot,trans=aligner.rotran;verified=review.geom.rmsd(pa@rot+trans,pb)
        assert abs(verified-row['relative_to_seed']['binder_ca_rmsd_after_target_fit'])<1e-6
        entry['independent_alignment_verified']=True
        out.append(entry)
    output={'selection_basis':'Manual representatives covering target, source/background, quality tradeoffs and information value; no new numerical quality gate or automatic score. Not a wet-lab order.',
            'representatives':out}
    (OUT/'representatives.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
    with (OUT/'representatives.fasta').open('w') as f:
        for r in out:f.write(f">{r['label']}|{r['target']}|{r['candidate_id']}\n{r['sequence']}\n")
    with (OUT/'representatives.tsv').open('w') as f:
        fields=['label','target','candidate_id','priority','reason','sequence','cdr1','cdr2','cdr3','iptm','ipsae','pdockq2','shape_comp','surface_hydrophobicity','sc_rmsd','evaluation_id','structure_id']
        writer=csv.DictWriter(f,fieldnames=fields,delimiter='\t');writer.writeheader()
        for r in out:
            writer.writerow({k:r[k] for k in ['label','target','candidate_id','priority','reason','sequence','evaluation_id','structure_id']}|r['cdrs']|
                {'iptm':r['metrics']['external_iptm'],'ipsae':r['metrics']['ipsae'],'pdockq2':r['metrics']['pdockq2'],
                 'shape_comp':r['metrics']['interface_shape_comp'],'surface_hydrophobicity':r['metrics']['surface_hydrophobicity'],'sc_rmsd':r['metrics']['sc_rmsd']})
    ilrows=[r for r in rows if r['target']=='il4ra' and r['extra_cysteines_imgt']]
    proof={'representative_alignment_checks':len(out),'il4ra_noncanonical_cys':[{'candidate_id':r['candidate_id'],'sulfur':sulfur_distances(r)} for r in ilrows],
           'note':'IL4RA seed already has the two noncanonical Cys; distances in AF3 predictions are consistent with pairing but not measured bond occupancy.'}
    (OUT/'verification.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
    print('representatives',len(out))
    for r in out:print(r['label'],r['candidate_id'],'local_sample_RMSD',round(r['local_sample_pose']['binder_ca_rmsd_after_sample1_interface_target_fit'],3))


if __name__=='__main__':main()
