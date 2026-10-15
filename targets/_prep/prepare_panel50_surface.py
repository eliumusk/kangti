"""Prepare the 2026-10-03 surface/receptor panel of 14 human antigens; never predict/reward.

Run: assets/envs/biology/bin/python targets/_prep/prepare_panel50_surface.py [target ...]
Existing frozen MSA/provenance are required. Completed entries are published
atomically in panel50-surface-validation-20261003.json only after real tool validation.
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
                           coords, cdist, MMCIF2Dict, AA, surface_hotspots)

PANEL = [{'id': 'pd1',
  'name': 'PD1 IgV domain C93S / pembrolizumab-site exploration',
  'pdb': '5B8C',
  'antigen': 'C',
  'receptor': 'B',
  'seed': '7D12',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '116-aa continuous observed PD1 IgV construct, including deposited expression-tag residues and C93S '
          '(author numbering), not wild-type full-length PD1. Site is the pembrolizumab heavy-variable-domain '
          'contact patch; its Fab/Fv is not a VHH and is not used as the seed. Light chain, membrane and glycans '
          'omitted; initial 7D12 has unknown PD1 binding.'},
 {'id': 'tigit',
  'name': 'TIGIT IgV / CD155-site exploration',
  'pdb': '3UDW',
  'antigen': 'A',
  'receptor': 'C',
  'seed': 'VHH2',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '105-aa continuous observed human TIGIT IgV domain, author23-127. Site from human CD155/PVR domain C; '
          'the receptor name does not imply a viral protein input. Membrane, glycans and TIGIT '
          'cis-dimer/ligand-assembly context omitted. This is an independently folded IgV domain for binding '
          'exploration, not a model of intact cellular signaling.'},
 {'id': 'lag3-d34',
  'name': 'LAG3 domains D3-D4 / scFv-site exploration',
  'pdb': '7TZH',
  'antigen': 'B',
  'receptor': 'A',
  'seed': '7D12',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '173-aa continuous observed LAG3 D3-D4 construct, author262-434; source independently expressed D3-D4, '
          'no arbitrary internal-gap deletion. Other chains in the same entry have gaps and are excluded. Site '
          'from scFvF7 A, not a VHH. D1/D2, membrane and glycans omitted; findings cannot establish blockade of '
          'the absent D1 ligand site.'},
 {'id': 'tim3',
  'name': 'TIM3 IgV / M6903-site exploration',
  'pdb': '6TXZ',
  'antigen': 'A',
  'receptor': 'H',
  'seed': 'VHH2',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '109-aa continuous observed human HAVCR2/TIM3 IgV, author22-130; human checkpoint protein, not a viral '
          'protein despite its historical name. Site from M6903 Fab heavy chain H. Fab light chain, mucin/stalk '
          'region, membrane and glycans omitted; unrelated scaffold binding is unknown.'},
 {'id': 'her2-d4-fragment',
  'name': 'HER2 domain-IV experimental fragment / repebody-site exploration',
  'pdb': '6LBX',
  'antigen': 'B',
  'receptor': 'A',
  'seed': '7D12',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '72-aa observed continuous part (author530-601, including N-terminal expression Gln) of the separately '
          'expressed 96-aa HER2 domain-IV fragment in 6LBX. Five deposited intrafragment disulfides remain wholly '
          'present. This is not complete domain IV or full HER2; unobserved terminal construct residues are '
          'explicitly omitted. Repebody Rb-H2 chain A defines the contact patch; it is not an antibody or the new '
          'VHH seed. Exact truncated-construct binding is unmeasured.'},
 {'id': 'ox40',
  'name': 'OX40 extracellular construct / antibody-site exploration',
  'pdb': '8AG1',
  'antigen': 'A',
  'receptor': 'H',
  'seed': 'VHH2',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '138-aa continuous observed human OX40 chain A, with deposited M52L sequence conflict (author '
          'numbering). Chain a has internal gaps and is not used. Site from cognate Fab heavy chain H; membrane, '
          'glycans, light chain and trimeric-ligand signaling context omitted. Unrelated VHH binding is unknown.'},
 {'id': '4-1bb',
  'name': '4-1BB extracellular domain / experimental VHH',
  'pdb': '7D4B',
  'antigen': 'A',
  'binder': 'B',
  'seed': '7D4B anti-4-1BB VHH',
  'kind': 'experimental_cognate_complex',
  'note': '139-aa continuous observed human 4-1BB ectodomain with 125-aa IMGT-covered experimentally paired VHH '
          'B; retain source pose. One deposited C-terminal Leu outside the ANARCII domain boundary is omitted and '
          'mapped explicitly. Includes observed deposited expression-tag residues. Glycans, membrane and '
          'multivalent receptor/ligand signaling context omitted. The source complex supplies structural '
          'evidence, not a recreated affinity or agonism measurement.',
  'binder_slice': [0, -1]},
 {'id': 'caix-catalytic',
  'name': 'CAIX soluble catalytic-domain variant / surface exploration',
  'pdb': '5DVX',
  'antigen': 'A',
  'geometric_patch': True,
  'seed': '7D12',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '260-aa continuous independently expressed catalytic-domain solubility variant. Exact source '
          'sequence-difference table identifies C174S/L183S/A213K/A258K/F259Y/M350S (author numbering); entity '
          'mutation text uses conflicting numbers and raw records are preserved. C174S removes the native '
          'intermolecular-disulfide cysteine. Zinc, other ligands, glycans, proteoglycan domain and membrane are '
          'omitted by the protein-only A/B protocol, so catalytic competence/metal-dependent geometry is not '
          'tested. Hotspots are a geometric surface hypothesis, not a validated epitope.'},
 {'id': 'bace1',
  'name': 'BACE1 soluble catalytic construct / surface exploration',
  'pdb': '1FKN',
  'antigen': 'A',
  'geometric_patch': True,
  'seed': 'VHH2',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '391-aa continuous observed soluble human BACE1 catalytic construct, deposited UniProt46-436 mapping '
          'retained. Synthetic inhibitor, glycans, transmembrane helix and cellular pH context omitted. The full '
          'deposited continuous protein is retained; no arbitrary lobes or gap concatenation. Hotspots are a '
          'geometric surface hypothesis, not inhibitor or experimentally validated antibody contacts. Unrelated '
          'VHH binding is unknown.'},
 {'id': 'cd16a',
  'name': 'CD16A V158 ectodomain / Affimer-site exploration',
  'pdb': '5ML9',
  'antigen': 'A',
  'receptor': 'B',
  'seed': '7D12',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '172-aa continuous observed CD16A ectodomain, author3-174; F158V allele difference in deposited '
          'sequence record. Affimer F4 chain B supplies a measured structural contact patch but is not a VHH and '
          'is not used as the seed. Glycans and membrane omitted; Fc-glycan-dependent binding cannot be inferred '
          'from the protein-only model.'},
 {'id': 'cd28',
  'name': 'CD28 Ig-like domain / antibody-site exploration',
  'pdb': '1YJD',
  'antigen': 'C',
  'receptor': 'H',
  'seed': 'VHH2',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '118-aa continuous observed independently folded CD28 extracellular Ig-like domain from antibody '
          'complex. Site from Fab heavy chain H. Membrane, glycans and physiological disulfide-linked CD28 dimer '
          'context omitted; this input does not test signaling or agonism. Unrelated VHH binding is unknown.'},
 {'id': 'cd80',
  'name': 'CD80 soluble ectodomain / CTLA4-site exploration',
  'pdb': '1I8L',
  'antigen': 'A',
  'receptor': 'C',
  'seed': '7D12',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '199-aa continuous observed soluble human CD80 two-Ig-domain construct. Site from the corresponding '
          'CTLA4 domain in the same crystal; confirm partner C in contact audit. Membrane, glycans and oligomeric '
          'cell-surface arrangement omitted. A single independently folded receptor chain is studied, not a '
          'complete cellular signaling assembly.'},
 {'id': 'cd40',
  'name': 'CD40 deglycosylated ectodomain / experimental human dAb',
  'pdb': '5IHL',
  'antigen': 'D',
  'binder': 'E',
  'seed': '3H56-5 human heavy-chain dAb',
  'kind': 'experimental_cognate_complex',
  'note': '165-aa continuous observed human CD40 D paired with a 116-aa IMGT-covered single heavy-chain domain '
          'antibody E. Two deposited N-terminal residues ST outside the ANARCII heavy-domain boundary are omitted '
          'with residue mapping retained. This is a human dAb, not a camelid VHH; the shared tool supports a '
          'complete IMGT-numberable heavy domain. PNGase F deglycosylation converts source Asn153/180 to Asp '
          'where deposited; preserve exact observed sequence. Membrane, glycans and multivalent ligand signaling '
          'context omitted. Structural support does not recreate measured affinity or functional outcome.',
  'binder_slice': [2, None]},
 {'id': 'cd86',
  'name': 'CD86 IgV receptor-binding domain / CTLA4-site exploration',
  'pdb': '1I85',
  'antigen': 'A',
  'receptor': 'D',
  'seed': 'VHH2',
  'kind': 'unrelated_scaffold_unknown_binding',
  'note': '110-aa continuous observed independently expressed human CD86 receptor-binding IgV domain. Site '
          'transferred by sequence identity from same-crystal CD86 B / CTLA4 D contact pair to the complete '
          '110-aa observed chain A; A itself is not directly adjacent to CTLA4 in the asymmetric unit. CTLA4 is '
          'not an antibody. Membrane-proximal domain, glycans and cell-surface assembly omitted; VHH binding and '
          'immunological function remain unmeasured.',
  'reference_antigen': 'B'}]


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
    path=ROOT/'targets/_validation/panel50-surface-validation-20261003.json'
    state=json.loads(path.read_text()) if path.exists() else {'status':'in_progress','targets':[]}
    state['targets']=[x for x in state['targets'] if x['target']!=value['target']]+[value]
    state['status']='completed' if len(state['targets'])==len(PANEL) and all(x['validated'] for x in state['targets']) else 'in_progress'
    state['updated_at']=datetime.now(timezone.utc).isoformat()
    temp=path.with_suffix('.tmp')
    save(temp,state);temp.replace(path)



def hypothesis_hotspots(residues):
    """Declared accessible internal patch, avoiding exposed construct termini."""
    from Bio.PDB.SASA import ShrakeRupley
    c = normalized(residues, 'A')
    ShrakeRupley(n_points=240).compute(c, level='R')
    exposed = sorted([r for r in c if 10 < r.id[1] <= len(residues)-10], key=lambda r:r.sasa, reverse=True)
    anchor = exposed[0]
    near = [r for r in exposed[1:] if r.sasa > 25 and 4 <= np.linalg.norm(r['CA'].coord-anchor['CA'].coord) <= 12]
    chosen = [anchor]+near[:2]
    if len(chosen)!=3: raise ValueError('Insufficient exposed internal patch residues')
    return [r.id[1] for r in chosen], [{'position':r.id[1], 'amino_acid':AA[r.resname], 'sasa_angstrom2':round(r.sasa,3)} for r in chosen]


def sidechain_audit(c):
    expected = {
        'A':'CB', 'R':'CB CG CD NE CZ NH1 NH2', 'N':'CB CG OD1 ND2', 'D':'CB CG OD1 OD2',
        'C':'CB SG', 'Q':'CB CG CD OE1 NE2', 'E':'CB CG CD OE1 OE2', 'G':'',
        'H':'CB CG ND1 CD2 CE1 NE2', 'I':'CB CG1 CG2 CD1', 'L':'CB CG CD1 CD2',
        'K':'CB CG CD CE NZ', 'M':'CB CG SD CE', 'F':'CB CG CD1 CD2 CE1 CE2 CZ',
        'P':'CB CG CD', 'S':'CB OG', 'T':'CB OG1 CG2', 'W':'CB CG CD1 CD2 NE1 CE2 CE3 CZ2 CZ3 CH2',
        'Y':'CB CG CD1 CD2 CE1 CE2 CZ OH', 'V':'CB CG1 CG2'}
    missing=[]
    for r in c:
        names=set(expected[AA[r.resname]].split())-set(a.name for a in r)
        if names: missing.append({'position':r.id[1], 'amino_acid':AA[r.resname], 'missing_sidechain_heavy_atoms':sorted(names)})
    return {'missing_sidechain_heavy_atom_count':sum(len(x['missing_sidechain_heavy_atoms']) for x in missing),
            'affected_residues':missing, 'all_standard_sidechain_heavy_atoms_present':not missing,
            'added_or_repaired_atoms':False, 'note':'Backbone continuity is a separate check. OXT, hydrogen atoms, glycans and nonprotein cofactors are not counted as standard sidechain atoms.'}

def prepare(cfg):
    name=cfg['id'];folder=ROOT/'targets'/name
    existing=ROOT/'targets/_validation/panel50-surface-validation-20261003.json'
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
    partner = None if cfg.get('geometric_patch') else chain(refpath,cfg.get('binder',cfg.get('receptor')))
    if partner is None:
        hotspots, contacts = hypothesis_hotspots(rs)
        hotspot_source = 'Declared solvent-exposed geometric surface patch; not an experimentally validated epitope'
    else:
        hotspots,contacts=choose_hotspots(rs,reference_rs,partner)
        hotspot_source = f'{cfg.get("reference",cfg["pdb"])} antigen {refchain}, partner {partner.id}; closest matched-residue heavy-atom contacts'
    if cfg.get('binder'):
        seedpath=refpath;seedchain=cfg['binder'];seed_rs=canonical(partner)
        if cfg.get('binder_slice'):
            seed_rs = seed_rs[slice(*cfg['binder_slice'])]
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
    spec['reward_version']=f'germinal-af3-{name}-target-msa-screening-20261003'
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
    provenance={'source_pdb':cfg['pdb'],'source_chain':cfg['antigen'],'source_model':1,'source_method':structure.get('_exptl.method'),'source_title':structure.get('_struct.title'),'residue_mapping':residue_map(path,cfg['antigen'],rs),'binder_residue_mapping':residue_map(seedpath,seedchain,seed_rs),'antigen_continuity':target_check,'binder_continuity':binder_check,'seed_kind':cfg['kind'],'binder_format':('human_single_heavy_domain_dAb' if name=='cd40' else 'VHH'),'seed_scaffold':cfg['seed'],'seed_scaffold_source':str(seedpath.relative_to(ROOT)),'seed_scaffold_source_sha256':sha(seedpath),'seed_source_chain':seedchain,'seed_cysteine_count':sequence.count('C'),'seed_pose':pose,'hotspot_source':hotspot_source,'hotspot_details':contacts,'prepared_seed_is_known_binder':exact,'structural_evidence':{'original_antigen_cognate_VHH_complex':bool(cfg.get('binder')),'exact_prepared_pair_retains_experimentally_observed_coordinates':exact,'note':'A crystal structure is structural support, not a recreated affinity, functional or biological-success measurement.'},'measurement_evidence':{'affinity_or_function_assay_performed':False,'experimental_positive_or_negative_label_assigned':False,'prepared_construct_binding_status':'structurally_observed_pair' if exact else 'unknown'},'limitations':cfg['note'],'source_files':local_sources,'seed_sha256':sha(folder/'seed-complex.pdb'),'target_sha256':sha(folder/'target.pdb'),'sequence_sha256':sha(folder/'antigen.fasta'),'numbering_sha256':sha(output/'numbering.json'),'coordinate_transformation':'Selected observed continuous canonical residues, original model 1, heavy atoms/selected altloc; no internal gap concatenation or invented coordinates; renumber A/B consecutively. See seed_pose for explicit crop/rigid transfer.'}
    distances=cdist(coords(list(target)),coords(list(binder)))
    provenance['sidechain_completeness']={'A':sidechain_audit(target),'B':sidechain_audit(binder)}
    provenance['prepared_cross_chain_geometry']={'minimum_heavy_atom_distance_angstrom':round(float(distances.min()),4),'atom_pairs_under_2_3_angstrom':int((distances<2.3).sum()),'is_scoring_gate':False}
    item['input_provenance']=provenance
    item['constraints']='Fixed antigen A sequence and specified hotspot patch. Submit complete canonical A/B coordinates with a single IMGT-numberable heavy-domain binder B; use the explicitly recorded VHH or human-dAb format. Optional initial seed; explore sequence, backbone and pose without a fixed mutation count. '+cfg['note']+' Binding of unmeasured prepared constructs is unknown; do not call them experimental negatives. Do not optimize submitted coordinates against an AF3 output to game sc_rmsd.'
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
    publish({'target':name,'site':item['id'],'validated':True,'validated_at':datetime.now(timezone.utc).isoformat(),'checks':{'load_context':True,'inspect':True,'number_complete_IMGT_heavy_domain':True,'validate_design':True,'prediction_input_MSA_hash_query':True,'continuous_backbones':True},'antigen_length':len(rs),'binder_length':len(sequence),'seed_kind':cfg['kind'],'binder_format':('human_single_heavy_domain_dAb' if name=='cd40' else 'VHH'),'reward_version':spec['reward_version'],'target_json_sha256':sha(folder/'target.json'),'seed_sha256':sha(folder/'seed-complex.pdb'),'msa_sha256':sha(msa),'measurement_evidence':provenance['measurement_evidence'],'prepared_cross_chain_geometry':provenance['prepared_cross_chain_geometry'],'missing_sidechain_heavy_atoms':{c:a['missing_sidechain_heavy_atom_count'] for c,a in provenance['sidechain_completeness'].items()}})
    print(name,'validated and published',len(rs),len(sequence),flush=True)


if __name__=='__main__':
    for cfg in PANEL:
        if len(sys.argv)==1 or cfg['id'] in sys.argv[1:]:prepare(cfg)
