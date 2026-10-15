"""Prepare the second 2026-10-02 human-antigen input panel; never predict/reward.

Run: assets/envs/biology/bin/python targets/_prep/prepare_extension.py [target ...]
Existing frozen MSA/provenance are required. Completed entries are published
atomically in extension-validation-20261002.json only after real tool validation.
"""
from pathlib import Path
import json
import sys
import subprocess
import copy
from datetime import datetime, timezone
import numpy as np
from Bio.PDB import Superimposer

from prepare_panel import (ROOT, sha, save, chain, canonical, seq, normalized,
                           write_pdb, align_mapping, choose_hotspots, place,
                           coords, cdist, MMCIF2Dict, AA)

PANEL = [
    dict(id='ctla4', name='CTLA4 extracellular Ig-like domain / nonblocking VHH', pdb='6RPJ', antigen='A', binder='B', seed='6RPJ nonblocking VHH', kind='experimental_cognate_complex',
         note='Continuous observed extracellular Ig-like domain, source author residues 3–120. One experimental antigen/VHH pair retained; membrane, glycans and physiological CTLA4 dimer context omitted. Nonblocking binder is not an inhibitory functional claim.'),
    dict(id='bcma', name='BCMA extracellular cysteine-rich domain / Nb1', pdb='8HXQ', antigen='D', binder='B', seed='8HXQ nanobody1', kind='experimental_cognate_complex',
         note='45-aa observed soluble extracellular construct, not full-length membrane BCMA. Crystal pair D/B retained; unobserved terminal residues omitted. Original construct is a synthetic human BCMA sequence.'),
    dict(id='vwf-a1', name='von Willebrand factor A1 / caplacizumab VHH', pdb='7EOW', antigen='A', binder='B', seed='caplacizumab VHH', kind='experimental_cognate_complex',
         note='202-aa continuous observed A1 domain (source label/auth 27–228; UniProt 1263–1464), not multimeric full-length vWF. One 128-aa VHH domain, not the therapeutic bivalent drug, retained. Crystal pose supports this isolated-domain structural interaction; no functional measurement is recreated.'),
    dict(id='hsa-d2', name='Human serum albumin domain II / MY6321', pdb='8Y9S', antigen='A', binder='B', seed='MY6321', kind='cognate_vhh_on_cropped_domain', auth_range=(196,383),
         note='Continuous albumin domain II, source mature-albumin author residues 196–383 (188 aa); domains I/III omitted. All source A/B contacts within 4.5A lie inside this domain. MY6321 is structurally observed binding full albumin, but binding/folding of this isolated prepared domain is unmeasured and UNKNOWN, not a validated positive or negative.'),
    dict(id='cd38', name='CD38 extracellular domain / transferred MU1053', pdb='1YH3', antigen='A', reference='5F1K', reference_antigen='A', binder='C', seed='MU1053', kind='cognate_vhh_pose_transferred',
         note='252-aa continuous CD38 from 1YH3 A; source mutations N100D/N164A/N209D/N219D and unresolved terminal residues retained/omitted exactly as deposited. MU1053 from 5F1K C is rigidly transferred by matched antigen C-alpha alignment; 5F1K antigen instead has Q49T/N100D/N164D/N209D/N219D. This composite and its altered construct are NOT an experimental complex or a measured binding positive. Membrane, glycans and oligomeric context omitted.'),
    dict(id='fgf2', name='FGF2 C69S/C87S receptor-site exploration', pdb='1CVS', antigen='A', receptor='C', seed='7D12', kind='unrelated_scaffold_unknown_binding',
         note='129-aa continuous observed FGF2 construct, source author16–144, with C69S/C87S (author numbering) substitutions. Site from same-crystal FGFR1 chain C. Receptor/heparan-sulfate assembly context is absent; this is an independently folded ligand construct, not the full signaling assembly.'),
    dict(id='epo', name='Erythropoietin engineered soluble construct', pdb='1EER', antigen='A', receptor='B', seed='VHH2', kind='unrelated_scaffold_unknown_binding',
         note='166-aa EPO construct with source N24K/N38K/N83K/P121N/P122S mutations, not wild-type glycosylated EPO. Site from same-crystal EPOR chain B. Both receptor chains and glycans omitted. Unrelated VHH2 scaffold has unknown binding.'),
    dict(id='il15', name='IL15 IL15RA-site exploration', pdb='2Z3Q', antigen='C', receptor='D', seed='7D12', kind='unrelated_scaffold_unknown_binding',
         note='117-aa continuous observed human IL15 construct (including observed expression-tag residues) from chain C; chain A has an internal gap and is intentionally excluded. Site from paired IL15RA chain D. Receptor/trans-presentation context omitted; unrelated scaffold binding is UNKNOWN.'),
]


def source(folder, pdb):
    path = folder/'sources'/f'{pdb}.cif'
    if not path.exists():
        import urllib.request
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(urllib.request.urlopen(f'https://files.rcsb.org/download/{pdb}.cif',timeout=90).read())
    return path


def residue_map(path, source_chain, residues):
    data=MMCIF2Dict(path)
    auth={}
    for ac,ls,ar,ins in zip(data['_atom_site.auth_asym_id'],data['_atom_site.label_seq_id'],data['_atom_site.auth_seq_id'],data['_atom_site.pdbx_PDB_ins_code']):
        if ac==source_chain and ls not in ('.','?'):auth[int(ls)]=(ar,ins)
    return [{'position':i,'amino_acid':AA[r.resname],'source_label_seq_id':r.id[1],'source_auth_seq_id':auth[r.id[1]][0],'source_insertion_code':auth[r.id[1]][1]} for i,r in enumerate(residues,1)]


def continuity(residues):
    if any(b.id[1]!=a.id[1]+1 for a,b in zip(residues,residues[1:])):
        raise ValueError('Internal sequence gap; do not concatenate separated segments')
    if any(not all(a in r for a in ('N','CA','C','O')) for r in residues):
        raise ValueError('Incomplete backbone')
    distances=[float(np.linalg.norm(a['C'].coord-b['N'].coord)) for a,b in zip(residues,residues[1:])]
    if not all(.9<d<1.8 for d in distances):raise ValueError('Peptide connectivity failure')
    return {'residues':len(residues),'min_adjacent_C_N_angstrom':round(min(distances),4),'max_adjacent_C_N_angstrom':round(max(distances),4),'internal_missing_residues':0}


def publish(value):
    path=ROOT/'targets/_validation/extension-validation-20261002.json'
    state=json.loads(path.read_text()) if path.exists() else {'status':'in_progress','targets':[]}
    state['targets']=[x for x in state['targets'] if x['target']!=value['target']]+[value]
    state['status']='completed' if len(state['targets'])==len(PANEL) and all(x['validated'] for x in state['targets']) else 'in_progress'
    state['updated_at']=datetime.now(timezone.utc).isoformat()
    temp=path.with_suffix('.tmp')
    save(temp,state);temp.replace(path)


def prepare(cfg):
    name=cfg['id'];folder=ROOT/'targets'/name
    existing=ROOT/'targets/_validation/extension-validation-20261002.json'
    if existing.exists() and any(x['target']==name and x.get('validated') for x in json.loads(existing.read_text())['targets']):
        print(name,'already published; frozen inputs unchanged',flush=True);return
    path=source(folder,cfg['pdb']);source_rs=canonical(chain(path,cfg['antigen']))
    mapping=residue_map(path,cfg['antigen'],source_rs)
    rs=source_rs
    if cfg.get('auth_range'):
        low,high=cfg['auth_range'];rs=[r for r,m in zip(source_rs,mapping) if low<=int(m['source_auth_seq_id'])<=high]
    target_check=continuity(rs);target=normalized(rs,'A')
    refpath=source(folder,cfg.get('reference',cfg['pdb']));refchain=cfg.get('reference_antigen',cfg['antigen'])
    reference_rs=canonical(chain(refpath,refchain))
    partner=chain(refpath,cfg.get('binder',cfg.get('receptor')))
    hotspots,contacts=choose_hotspots(rs,reference_rs,partner)
    if cfg.get('binder'):
        seedpath=refpath;seedchain=cfg['binder'];seed_rs=canonical(partner)
    else:
        seed_target='egfr' if cfg['seed']=='7D12' else 'il1b'
        seedpath=ROOT/f'targets/{seed_target}/sources'/('4KRL.cif' if cfg['seed']=='7D12' else '5M2J.cif')
        seedchain='B' if cfg['seed']=='7D12' else 'D';seed_rs=canonical(chain(seedpath,seedchain))
    binder_check=continuity(seed_rs);binder=normalized(seed_rs,'B');sequence=seq(seed_rs)
    spec=copy.deepcopy(json.loads((ROOT/'targets/pdl1/target.json').read_text()))
    item={'id':f'{name}-vhh-exploration','antigen_id':name,'name':cfg['name'],'pdb_id':cfg['pdb'],'sequence_file':f'targets/{name}/antigen.fasta','structure_file':f'targets/{name}/seed-complex.pdb','chain_sequences':{'A':seq(rs)},'binder_chain':'B','seed_binder_sequence':sequence,'hotspot_chain':'A','hotspots':hotspots}
    spec['targets']=[item];protocol=spec['measurement_protocol']
    msa=folder/'target.a3m';mp=folder/'msa-provenance.json'
    if not msa.exists() or not mp.exists():raise ValueError(f'{name}: waiting for frozen target MSA')
    if sha(msa)!=json.loads(mp.read_text())['sha256']:raise ValueError('MSA checksum mismatch')
    protocol.update(scope=cfg['name'],msa_mode='target',protocol_status='research_candidate_target_msa',target_msa={'path':str(msa.relative_to(ROOT)),'sha256':sha(msa)},buckets=[next(n for n in (256,384,512,640,768,1024) if n>=len(rs)+len(sequence))],note='Frozen target-only UniRef MSA; no binder/paired MSA or templates. Existing 15 structural-screening rules, not a calibrated cross-target binding classifier. Structural source evidence and experimental measurement evidence are recorded separately.')
    spec['reward_version']=f'germinal-af3-{name}-target-msa-screening-20261002'
    save(folder/'target.json',spec)
    output=folder/'numbering'
    if not output.exists():
        subprocess.run([sys.executable,str(ROOT/'src/tools.py'),'--target',name,'--workspace',str(ROOT),'number','--sequence',sequence,'--output',str(output.relative_to(ROOT))],check=True,cwd=ROOT,stdout=subprocess.DEVNULL)
    numbered=json.loads((output/'numbering.json').read_text())
    sys.path.insert(0,str(ROOT/'src'))
    from biology.numbering import mapping as imgt_mapping
    annotation=imgt_mapping(sequence,numbered['raw'])
    item.update({k:annotation[k] for k in ('cdr_positions','cdr3_positions')})
    pose={'method':'retained experimental coordinates of selected source pair','structure_evidence':True,'measurement_recreated':False}
    if cfg.get('reference'):
        mapped=align_mapping(rs,reference_rs)
        pairs=[(i,j) for j,i in mapped.items() if rs[i].resname==reference_rs[j].resname]
        sup=Superimposer();sup.set_atoms([rs[i]['CA'] for i,j in pairs],[reference_rs[j]['CA'] for i,j in pairs]);sup.apply(list(binder.get_atoms()))
        pose={'method':'rigid C-alpha least-squares transfer of a cognate VHH to a separate continuous antigen structure; no missing residues filled','matched_C_alpha_count':len(pairs),'alignment_rmsd_angstrom':round(sup.rms,5),'rotation':sup.rotran[0].tolist(),'translation':sup.rotran[1].tolist(),'source_antigen':f'{cfg["reference"]} {refchain}','destination_antigen':f'{cfg["pdb"]} {cfg["antigen"]}','structure_evidence_for_parent_pair':True,'exact_prepared_complex_experimentally_observed':False,'exact_prepared_construct_binding':'unknown'}
    elif not cfg.get('binder'):
        pose=place(target,binder,hotspots,item['cdr3_positions'])
    write_pdb(folder/'target.pdb',target);write_pdb(folder/'seed-complex.pdb',target,binder)
    (folder/'antigen.fasta').write_text(f'>{name}|{cfg["pdb"]}|{cfg["antigen"]}|observed_continuous_construct\n{seq(rs)}\n')
    local_sources=[]
    for p in sorted((folder/'sources').iterdir()):
        if p.suffix=='.cif':url=f'https://files.rcsb.org/download/{p.stem}.cif'
        elif '-' in p.stem:
            pdb,entity=p.stem.split('-',1);url=f'https://data.rcsb.org/rest/v1/core/polymer_entity/{pdb}/{entity}'
        else:url=f'https://data.rcsb.org/rest/v1/core/entry/{p.stem}'
        local_sources.append({'path':str(p.relative_to(ROOT)),'url':url,'sha256':sha(p)})
    structure=MMCIF2Dict(path)
    exact=cfg['kind']=='experimental_cognate_complex'
    provenance={'source_pdb':cfg['pdb'],'source_chain':cfg['antigen'],'source_model':1,'source_method':structure.get('_exptl.method'),'source_title':structure.get('_struct.title'),'residue_mapping':residue_map(path,cfg['antigen'],rs),'binder_residue_mapping':residue_map(seedpath,seedchain,seed_rs),'antigen_continuity':target_check,'binder_continuity':binder_check,'seed_kind':cfg['kind'],'seed_scaffold':cfg['seed'],'seed_scaffold_source':str(seedpath.relative_to(ROOT)),'seed_scaffold_source_sha256':sha(seedpath),'seed_source_chain':seedchain,'seed_cysteine_count':sequence.count('C'),'seed_pose':pose,'hotspot_source':f'{cfg.get("reference",cfg["pdb"])} antigen {refchain}, partner {partner.id}; closest matched-residue heavy-atom contacts','hotspot_details':contacts,'prepared_seed_is_known_binder':exact,'structural_evidence':{'original_antigen_cognate_VHH_complex':bool(cfg.get('binder')),'exact_prepared_pair_retains_experimentally_observed_coordinates':exact,'note':'A crystal structure is structural support, not a recreated affinity, functional or biological-success measurement.'},'measurement_evidence':{'affinity_or_function_assay_performed':False,'experimental_positive_or_negative_label_assigned':False,'prepared_construct_binding_status':'structurally_observed_pair' if exact else 'unknown'},'limitations':cfg['note'],'source_files':local_sources,'seed_sha256':sha(folder/'seed-complex.pdb'),'target_sha256':sha(folder/'target.pdb'),'sequence_sha256':sha(folder/'antigen.fasta'),'numbering_sha256':sha(output/'numbering.json'),'coordinate_transformation':'Selected observed continuous canonical residues, original model 1, heavy atoms/selected altloc; no internal gap concatenation or invented coordinates; renumber A/B consecutively. See seed_pose for explicit crop/rigid transfer.'}
    distances=cdist(coords(list(target)),coords(list(binder)))
    provenance['prepared_cross_chain_geometry']={'minimum_heavy_atom_distance_angstrom':round(float(distances.min()),4),'atom_pairs_under_2_3_angstrom':int((distances<2.3).sum()),'is_scoring_gate':False}
    item['input_provenance']=provenance
    item['constraints']='Fixed antigen A sequence and specified hotspot patch. Submit complete canonical A/B coordinates with a single IMGT-numberable VHH B. Optional initial seed; explore sequence, backbone and pose without a fixed mutation count. '+cfg['note']+' Binding of unmeasured prepared constructs is unknown; do not call them experimental negatives. Do not optimize submitted coordinates against an AF3 output to game sc_rmsd.'
    save(folder/'target.json',spec);save(folder/'provenance.json',provenance)
    from biology.measure import validate_design
    from biology.predict import prediction_input
    from settings import load_context
    ctx=load_context(name,ROOT)
    validate_design({'sequence':sequence},ctx['target'],folder/'seed-complex.pdb')
    prediction_input(ROOT,protocol,item,{'sequence':sequence})
    inspection=folder/'inspection'
    if not inspection.exists():
        subprocess.run([sys.executable,str(ROOT/'src/tools.py'),'--target',name,'--workspace',str(ROOT),'inspect','--structure',str((folder/'seed-complex.pdb').relative_to(ROOT)),'--output',str(inspection.relative_to(ROOT))],check=True,cwd=ROOT,stdout=subprocess.DEVNULL)
    assert json.loads((inspection/'result.json').read_text())['chain_sequences']=={'A':seq(rs),'B':sequence}
    (folder/'README.md').write_text(f'# {cfg["name"]}\n\n{cfg["note"]}\n\nSeed kind: `{cfg["kind"]}`. Antigen {len(rs)} aa / binder {len(sequence)} aa; {sequence.count("C")} binder cysteines. Hotspots are new A-chain positions {hotspots}.\n\nSource structures, REST metadata, exact residue maps, modifications and hashes are preserved in `sources/` and `provenance.json`. Actual `numbering/` and `inspection/` tool calls passed. A source structure is not a recreated affinity/functional measurement; no experimental binary outcome is assigned. No AF3/reward calculation was run in input preparation.\n')
    publish({'target':name,'site':item['id'],'validated':True,'validated_at':datetime.now(timezone.utc).isoformat(),'checks':{'load_context':True,'inspect':True,'number_complete_IMGT_VHH':True,'validate_design':True,'prediction_input_MSA_hash_query':True,'continuous_backbones':True},'antigen_length':len(rs),'binder_length':len(sequence),'seed_kind':cfg['kind'],'reward_version':spec['reward_version'],'target_json_sha256':sha(folder/'target.json'),'seed_sha256':sha(folder/'seed-complex.pdb'),'msa_sha256':sha(msa),'measurement_evidence':provenance['measurement_evidence'],'prepared_cross_chain_geometry':provenance['prepared_cross_chain_geometry']})
    print(name,'validated and published',len(rs),len(sequence),flush=True)


if __name__=='__main__':
    for cfg in PANEL:
        if len(sys.argv)==1 or cfg['id'] in sys.argv[1:]:prepare(cfg)
