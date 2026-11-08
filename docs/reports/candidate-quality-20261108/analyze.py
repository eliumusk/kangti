"""Review the 336 new passing sequences using saved, within-round evidence only.

No model calls, reward reruns, family thresholds or scientific rule changes.
Representative measurements are always from the earliest valid within-round pass.
Existing alternate AF3 samples are inspected for confidence and pose consistency;
their full V4 geometry is not recomputed, so this is not a second pass verdict.
"""
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache
import csv
import hashlib
import importlib.util
import json
import re

import numpy as np
from Bio.PDB import MMCIFParser
from Bio.Data.PDBData import protein_letters_3to1

from lab import Lab
from lab.discovery import Catalogue, Discovery, cdr_profile, edit_distance
from lab.facts import Facts
from biology.numbering import mapping
from biology.af3 import inspect_structure

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT/'runs/20261108-vhh-skills-fleet-001'
OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('prior_panel_review', OUT.parent/'pass-panel-review-20261107/analyze.py')
geom = importlib.util.module_from_spec(spec)
spec.loader.exec_module(geom)


@lru_cache(maxsize=128)
def read_json(path):
    return json.loads(Path(path).read_text())


def annotation(catalogue, cid):
    seq=catalogue.candidates[cid].sequence
    for e in catalogue.evaluations:
        if e.candidate_id != cid or not e.source.get('outputs',{}).get('output'):continue
        path=catalogue.lab.workspace.path(e.source['outputs']['output'])/'candidates'/cid/'numbering.json'
        if path.exists():
            value=read_json(str(path))
            mapping(seq,value['raw'])
            return value,str(path)
    for obj in catalogue.state.values():
        if obj.kind=='job' and obj.request['operation']=='inspect.input':
            for item in obj.result.get('items',[]):
                if item.get('candidate_id')==cid and item.get('numbering'):
                    mapping(seq,item['numbering']['raw'])
                    return item['numbering'],'inspect:'+obj.id
    return None,None


def numbered_residues(numbering):
    items=[(tuple(key),aa) for key,aa in numbering['raw']['numbering'] if aa!='-']
    return {key:(i,aa) for i,(key,aa) in enumerate(items)}


def pose(prediction, reference, numbering, seed_numbering):
    assert prediction['A']['sequence']==reference['A']['sequence']
    rot,trans=geom.fit(prediction['A']['ca'],reference['A']['ca'])
    a,b=numbered_residues(numbering),numbered_residues(seed_numbering)
    common=sorted(a.keys() & b.keys())
    framework=[k for k in common if not (27<=k[0]<=38 or 56<=k[0]<=65 or 105<=k[0]<=117)]
    cdr=[k for k in common if k not in framework]
    value={'target_ca_rmsd':geom.rmsd(prediction['A']['ca']@rot+trans,reference['A']['ca']),
           'matched_imgt_ca':len(common),'candidate_ca':len(a),'seed_ca':len(b)}
    for label,keys in [('binder',common),('framework',framework),('cdr',cdr)]:
        value[label+'_ca_rmsd_after_target_fit']=geom.rmsd(
            prediction['B']['ca'][[a[k][0] for k in keys]]@rot+trans,
            reference['B']['ca'][[b[k][0] for k in keys]])
    for threshold in (4,5,6):
        cp,rp=geom.contacts(prediction,threshold),geom.contacts(reference,threshold)
        ce,re={a for a,b in cp},{a for a,b in rp}
        value[f'epitope_jaccard_{threshold}A']=geom.overlap(ce,re)
        if threshold==5:
            value['target_contacts_5A']=sorted(ce)
            value['seed_contact_retention_5A']=len(ce&re)/len(re) if re else None
            value['terminal_target_contact_positions_5A']=sorted(ce & {1,2,len(prediction['A']['ca'])-1,len(prediction['A']['ca'])})
    return value


def alternate_samples(metric_row, cid, target_seq, sequence, checks):
    provenance=metric_row['artifact_provenance']
    files=provenance['af3_files']
    for entry in files.values():
        assert hashlib.sha256(Path(entry['path']).read_bytes()).hexdigest()==entry['sha256']
    base=Path(files['summary']['path']).parent
    samples=[];models=[]
    parser=MMCIFParser(QUIET=True,auth_chains=False,auth_residues=False)
    for item in provenance['ranking']:
        name=f"seed-{item['seed']}_sample-{item['sample']}"
        summary=base/name/f'{cid}_{name}_summary_confidences.json'
        confidence=base/name/f'{cid}_{name}_confidences.json'
        cif=base/name/f'{cid}_{name}_model.cif'
        summary_data=read_json(str(summary));full=read_json(str(confidence))
        info=inspect_structure(cif,full)
        assert info['protein_sequences']=={'A':target_seq,'B':sequence}
        row={'seed':item['seed'],'sample':item['sample'],'iptm':summary_data['iptm'],
             'ptm':summary_data['ptm'],'ranking_score':float(item['ranking_score']),
             'path':str(cif),'iptm_meets_existing_gate':summary_data['iptm']>=checks['external_iptm']['threshold']}
        binder=[v for ch,v in zip(full['atom_chain_ids'],full['atom_plddts']) if ch=='B']
        row['binder_atom_plddt_mean']=float(np.mean(binder))/100
        model=parser.get_structure(name,str(cif))[0]
        ca={chain:np.array([r['CA'].coord for r in model[chain]],dtype=float) for chain in ('A','B')}
        models.append(ca);samples.append(row)
    consistency=None
    if len(models)==2:
        rot,trans=geom.fit(models[0]['A'],models[1]['A'])
        consistency=geom.rmsd(models[0]['B']@rot+trans,models[1]['B'])
    return {'samples':samples,'all_samples_meet_iptm_gate':all(x['iptm_meets_existing_gate'] for x in samples),
            'binder_ca_rmsd_between_samples_after_target_fit':consistency,
            'meaning':'Same fixed AF3 seed, different diffusion samples; confidence/pose check only, not independent V4 or experimental validation.'}


def exact_gates(checks,rules):
    exact=[];margins={}
    for name,c in checks.items():
        if rules[name].get('advisory') or c['op']=='eq' or type(c['value']) not in (int,float):continue
        delta=c['value']-c['threshold'] if c['op'] in ('gt','ge') else c['threshold']-c['value']
        margins[name]=round(delta,6)
        if abs(delta)<1e-9:exact.append(name)
    return exact,margins


def main():
    analysis=read_json(str(RUN/'analysis.json'));all_rows=[];targets={}
    for target,rounds in analysis['models'].items():
        expected=[cid for rd in rounds for cid in rd['research']['new_pass_ids']]
        if not expected:continue
        lab=Lab.open(RUN/target/'campaign')
        last=read_json(str(RUN/target/rounds[-1]['stage']/'at-agent-exit.json'))
        state=lab.store.read_at(last['boundary']);discovery=Discovery(lab,state);facts=Facts(lab,state)
        eligible_evaluations=set();stages={}
        for rd in rounds:
            start=read_json(str(RUN/target/rd['stage']/'before.json'))
            end=read_json(str(RUN/target/rd['stage']/'at-agent-exit.json'))
            for eid in set(end['ids']['evaluation'])-set(start['ids']['evaluation']):
                if state[eid].created_at<=rd['cutoff']:
                    eligible_evaluations.add(eid);stages[eid]=rd['stage']
        seed=lab.seed();seed_seq=state[seed['candidate_id']].sequence
        seed_numbering,seed_numbering_source=annotation(discovery.local,seed['candidate_id'])
        if seed_numbering is None:
            for cat in discovery.history:
                cid=next((c.id for c in cat.candidates.values() if c.sequence==seed_seq),None)
                if cid:seed_numbering,seed_numbering_source=annotation(cat,cid)
                if seed_numbering is not None:break
        assert seed_numbering is not None,target
        context=lab.workspace.context();target_seq=context['target']['chain_sequences']['A']
        reference=geom.load_structure(str(lab.workspace.path(state[seed['structure_id']].path)))
        assert reference['A']['sequence']==target_seq and reference['B']['sequence']==seed_seq
        history_refs=discovery.references(analysis['manifest']['created_at'])
        target_rows=[]
        for cid in expected:
            candidate=state[cid];seq=candidate.sequence
            evs=sorted((state[e] for e in eligible_evaluations if state[e].candidate_id==cid),key=lambda e:e.created_at)
            valid=[e for e in evs if discovery.local.valid(e)]
            ev=next(e for e in valid if e.verdict=='pass')
            output=lab.workspace.path(ev.source['outputs']['output']);directory=output/'candidates'/cid
            numbering=read_json(str(directory/'numbering.json'))
            ss=geom.seq_stats(seq,numbering,seed_seq,seed_numbering)
            predicted=geom.load_structure(str(directory/'prediction.pdb'))
            design=geom.load_structure(str(directory/'design.pdb'))
            assert predicted['B']['sequence']==seq and design['B']['sequence']==seq
            assert predicted['A']['sequence']==target_seq and design['A']['sequence']==target_seq
            metric_row=next(x for x in read_json(str(output/'metrics.json'))['candidates'] if x['id']==cid)
            exact,margins=exact_gates(ev.checks,facts.rules)
            origins=facts.origins_for(candidate)
            # First generation/importing source; structural remodelling remains in origins.
            primary=next((o for o in origins if o['method'] not in ('structure.repack','structure.perturb','prepare')
                          and not o['method'].startswith('predict.')),origins[0])
            row={'target':target,'candidate_id':cid,'sequence':seq,'length':len(seq),'stage':stages[ev.id],
                 'evaluation_id':ev.id,'structure_id':ev.structure_id,'method':primary['method'],
                 'origins':origins,'parent_ids':primary['parent_ids'],'metrics':{k:c['value'] for k,c in ev.checks.items()},
                 'hard_thresholds':{k:c['threshold'] for k,c in ev.checks.items() if not facts.rules[k].get('advisory')},
                 'hard_rule_margins':margins,'exact_numeric_gate_boundaries':exact,
                 'verdicts_across_submitted_structures':dict(Counter(e.verdict for e in valid)),
                 'submitted_evaluation_ids':[e.id for e in valid],
                 'other_failed_rules':dict(Counter(k for e in valid if e.verdict=='fail' for k in e.failed_rules)),
                 'existing_predictions':[{'id':p.id,'model':p.model,'metrics':p.metrics,'structure_id':p.structure_id}
                                          for p in state.values() if p.kind=='prediction' and p.candidate_id==cid],
                 'prediction_path':str(directory/'prediction.pdb'),'design_path':str(directory/'design.pdb'),
                 'numbering_path':str(directory/'numbering.json'),**ss,
                 'relative_to_seed':pose(predicted,reference,numbering,seed_numbering),
                 'af3_sample_consistency':alternate_samples(metric_row,cid,target_seq,seq,ev.checks),
                 'nearest_historical_pass':discovery.compare(cid,history_refs)}
            all_rows.append(row);target_rows.append(row)
        for row in target_rows:
            others=[(sum(edit_distance(x,y) for x,y in zip(row['cdrs'].values(),r['cdrs'].values())),r['candidate_id'])
                    for r in target_rows if r['candidate_id']!=row['candidate_id']]
            if others:
                distance,nearest=min(others);row['nearest_other_new_pass']={'candidate_id':nearest,'cdr_total_edits':distance}
            else:row['nearest_other_new_pass']=None
        seed_evals=[e for e in discovery.local.evaluations if e.candidate_id==seed['candidate_id'] and e.id in eligible_evaluations]
        target_meta=context['target']
        targets[target]={
            'count':len(target_rows),'seed_sequence':seed_seq,'seed_id':seed['candidate_id'],
            'seed_numbering_source':seed_numbering_source,'seed_cdrs':dict(zip(('cdr1','cdr2','cdr3'),cdr_profile(seed_seq,seed_numbering))),
            'seed_evaluations':[{'id':e.id,'verdict':e.verdict,'failed_rules':e.failed_rules,
                                 'metrics':{k:c['value'] for k,c in e.checks.items()}} for e in seed_evals],
            'source_pdb':target_meta.get('pdb_id'),'target_name':target_meta['name'],
            'antigen_length':len(target_seq),'input_provenance':target_meta.get('input_provenance',{}),
            'lengths':dict(Counter(r['length'] for r in target_rows)),
            'cdr_lengths':dict(Counter('/'.join(map(str,r['cdr_lengths'])) for r in target_rows)),
            'methods':dict(Counter(r['method'] for r in target_rows)),
            'framework_changed':sum(bool(r['framework_changes_imgt']) for r in target_rows),
            'extra_cys':sum(bool(r['extra_cysteines_imgt']) for r in target_rows),
            'missing_canonical_cys':sum(not r['canonical_cysteines_retained'] for r in target_rows),
            'cdr_sequons':sum(any(s['overlaps_cdr'] for s in r['sequons']) for r in target_rows),
            'exact_gate_counts':dict(Counter(k for r in target_rows for k in r['exact_numeric_gate_boundaries'])),
            'alternate_sample_iptm_below_gate':sum(not r['af3_sample_consistency']['all_samples_meet_iptm_gate'] for r in target_rows),
            'pass_and_fail_structures':sum('fail' in r['verdicts_across_submitted_structures'] for r in target_rows),
            'unique_cdr_tuples':len({tuple(r['cdrs'].values()) for r in target_rows}),
            'nearest_other_cdr_distance':geom.distribution(r['nearest_other_new_pass']['cdr_total_edits'] for r in target_rows if r['nearest_other_new_pass']),
            'metrics':{k:geom.distribution(r['metrics'][k] for r in target_rows)
                       for k in ('external_iptm','ipsae','pdockq2','sc_rmsd','surface_hydrophobicity','interface_shape_comp')},
            'seed_pose_rmsd':geom.distribution(r['relative_to_seed']['binder_ca_rmsd_after_target_fit'] for r in target_rows),
            'seed_epitope_jaccard':geom.distribution(r['relative_to_seed']['epitope_jaccard_5A'] for r in target_rows),
            'sample_pose_rmsd':geom.distribution(r['af3_sample_consistency']['binder_ca_rmsd_between_samples_after_target_fit'] for r in target_rows),
            'history_errors':discovery.history_errors}
        print('reviewed',target,len(target_rows), 'methods',targets[target]['methods'],flush=True)
    assert len(all_rows)==336
    summary={'source_run':str(RUN),'source_analysis_sha256':hashlib.sha256((RUN/'analysis.json').read_bytes()).hexdigest(),
             'definition':__doc__,'targets':targets}
    (RUN/'candidate-quality-analysis.json').write_text(json.dumps(summary|{'candidates':all_rows},ensure_ascii=False,indent=2)+'\n')
    compact=summary|{'targets':{t:{k:v for k,v in s.items() if k!='input_provenance'} for t,s in targets.items()}}
    (OUT/'summary.json').write_text(json.dumps(compact,ensure_ascii=False,indent=2)+'\n')
    fields=['target','candidate_id','stage','method','sequence','cdr1','cdr2','cdr3','length','seed_edits','framework_edits',
            'iptm','ipsae','pdockq2','shape_comp','surface_hydrophobicity','sc_rmsd','exact_numeric_boundaries',
            'additional_cys_imgt','cdr_sequons','all_samples_meet_iptm','sample_pose_rmsd_A','seed_pose_rmsd_A',
            'seed_epitope_jaccard','other_new_pass_cdr_distance','evaluation_verdict_counts','evaluation_id','structure_id']
    with (OUT/'all-candidates.tsv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t');w.writeheader()
        for r in all_rows:
            w.writerow({k:r[k] for k in ('target','candidate_id','stage','method','sequence','length','evaluation_id','structure_id')}|
                r['cdrs']|{'seed_edits':r['full_sequence_edits_to_seed'],'framework_edits':len(r['framework_changes_imgt']),
                'iptm':r['metrics']['external_iptm'],'ipsae':r['metrics']['ipsae'],'pdockq2':r['metrics']['pdockq2'],
                'shape_comp':r['metrics']['interface_shape_comp'],'surface_hydrophobicity':r['metrics']['surface_hydrophobicity'],
                'sc_rmsd':r['metrics']['sc_rmsd'],'exact_numeric_boundaries':','.join(r['exact_numeric_gate_boundaries']),
                'additional_cys_imgt':','.join(r['extra_cysteines_imgt']),'cdr_sequons':','.join(s['motif']+'@'+str(s['start']) for s in r['sequons'] if s['overlaps_cdr']),
                'all_samples_meet_iptm':r['af3_sample_consistency']['all_samples_meet_iptm_gate'],
                'sample_pose_rmsd_A':round(r['af3_sample_consistency']['binder_ca_rmsd_between_samples_after_target_fit'],3),
                'seed_pose_rmsd_A':round(r['relative_to_seed']['binder_ca_rmsd_after_target_fit'],3),
                'seed_epitope_jaccard':round(r['relative_to_seed']['epitope_jaccard_5A'],3),
                'other_new_pass_cdr_distance':r['nearest_other_new_pass']['cdr_total_edits'] if r['nearest_other_new_pass'] else '',
                'evaluation_verdict_counts':json.dumps(r['verdicts_across_submitted_structures'])})


if __name__=='__main__':main()
