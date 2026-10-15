"""Prepare 12 soluble/domain antigen inputs for the 50-antigen panel.

Run with assets/envs/biology/bin/python targets/_prep/prepare_panel50_soluble.py [target ...].
Use --msa once to retrieve/freeze the target-only UniRef batch. Never predicts/scores.
Published targets are immutable; incomplete inputs are not queue eligible.
"""
from pathlib import Path
import copy, hashlib, io, json, subprocess, sys, tarfile, time, urllib.request, urllib.parse
from datetime import datetime, timezone
import numpy as np
from Bio.PDB import Superimposer
from prepare_panel import (ROOT, sha, save, chain, canonical, seq, normalized, write_pdb,
                           align_mapping, choose_hotspots, coords, cdist, MMCIF2Dict, AA)
from prepare_extension import continuity, residue_map

PANEL = json.loads(r'''[
  {
    "id": "lyz",
    "name": "Human lysozyme / HL6 VHH",
    "pdb": "1OP9",
    "antigen": "B",
    "binder": "A",
    "seed": "HL6",
    "kind": "experimental_cognate_complex",
    "note": "Observed 130-aa mature human lysozyme and its cognate HL6 VHH; original crystal pair retained. No biological affinity or antibacterial outcome is recreated."
  },
  {
    "id": "cep164-ntd",
    "name": "CEP164 N-terminal domain / nanobody 36Z",
    "pdb": "7O0S",
    "antigen": "B",
    "binder": "A",
    "seed": "36Z",
    "kind": "experimental_cognate_complex",
    "note": "Observed continuous N-terminal CEP164 domain (103 aa), from the separately crystallized CEP164(1-109) construct. Missing terminal construct residues are omitted, no internal gap is joined. Not full-length centrosomal CEP164 and no cellular/TTBK2 recruitment claim."
  },
  {
    "id": "fxn",
    "name": "Human frataxin mature domain / 6B1 nanobody",
    "pdb": "9HO4",
    "antigen": "A",
    "binder": "C",
    "seed": "6B1",
    "kind": "experimental_cognate_complex",
    "note": "114-aa observed mature human frataxin construct; original crystal protein pair with 6B1 retained. Nanobody terminal tag residues outside its ANARCII-defined single VHH domain are explicitly removed. No iron/sulfur biogenesis assembly, mitochondrial context or functional rescue measurement.",
    "binder_label_range": [
      1,
      122
    ]
  },
  {
    "id": "mphosph8-cd",
    "name": "MPP8 chromodomain / nanobody 3A02",
    "pdb": "9H77",
    "antigen": "C",
    "binder": "A",
    "seed": "3A02",
    "kind": "experimental_cognate_complex",
    "note": "59-aa observed continuous isolated MPP8 chromodomain, not full-length MPHOSPH8 or the HUSH complex. No histone peptide is present in source crystal. Retains source single-domain construct and paired VHH; histone recognition or epigenetic activity is not assessed."
  },
  {
    "id": "arc-nl",
    "name": "Human ARC N-lobe / nanobody H11",
    "pdb": "8QF4",
    "antigen": "A",
    "binder": "E",
    "seed": "H11",
    "kind": "experimental_cognate_complex",
    "note": "67-aa observed continuous human ARC N-lobe from the experimentally isolated lobe construct. Omitted unresolved construct terminal residues and nanobody terminal tag residues are documented in maps. This is not full-length ARC, the C-terminal bilobe or an ARC capsid/oligomer. Source phosphate crystallization ion is omitted; no substrate or functional claim.",
    "binder_label_range": [
      3,
      128
    ]
  },
  {
    "id": "cfh",
    "name": "Complement factor H observed CCP fragment / nanobody",
    "pdb": "7WKI",
    "antigen": "A",
    "binder": "B",
    "seed": "7WKI anti-CFH VHH",
    "kind": "experimental_cognate_complex",
    "note": "127-aa continuous observed factor-H CCP-domain fragment (source label 60-186 of a 192-aa construct), with unobserved terminal construct residues omitted. The contiguous experimentally resolved domains and VHH contact are retained; not full-length 20-CCP factor H and no complement regulation or ultra-affinity numerical label is assigned. Observed author/UniProt residues1105-1231 comprise the C-terminal CCP19-20 fragment."
  },
  {
    "id": "isg15",
    "name": "Human ISG15 C78S / nanobody",
    "pdb": "9NN9",
    "antigen": "A",
    "binder": "B",
    "seed": "9NN9 ISG15 nanobody",
    "kind": "experimental_cognate_complex",
    "note": "153-aa observed continuous human ISG15 construct; source unresolved terminal residues/tag omitted, both ubiquitin-like domains retained. Original crystal pair A/B retained. Crystallization ethylene glycol/sulfate omitted; no covalent ISGylation partner or functional cytokine/conjugation outcome. Source C78S mutation is retained; this is not WT ISG15."
  },
  {
    "id": "cdkn2a",
    "name": "Human p16INK4a observed domain / nanobody",
    "pdb": "7OZT",
    "antigen": "BBB",
    "binder": "AAA",
    "seed": "7OZT anti-p16 nanobody",
    "kind": "experimental_cognate_complex",
    "note": "125-aa observed continuous p16INK4a construct from a nanobody stabilization study, source label29-153; unresolved terminal residues omitted. Exact deposited variant and construct are fixed, see source mutation metadata; do not infer wild-type protein or restored cell-cycle function from binding. Deposited observed sequence maps to WT P42771 positions10-134; the paper-wide mutant rescue claim does not label this input as a cancer mutant."
  },
  {
    "id": "cd9-ec2",
    "name": "Human CD9 EC2 domain / nanobody 4E8",
    "pdb": "6Z1V",
    "antigen": "A",
    "binder": "B",
    "seed": "4E8",
    "kind": "experimental_cognate_complex",
    "note": "80-aa continuous observed separately crystallized CD9 large extracellular (EC2) domain, retaining source N-terminal GS expression residues. Crystal EC2/VHH pair preserved; omitted terminal tag residues, crystallization polyethylene glycol/ethylene glycol/acetate, membrane and other tetraspanin partners. This is an isolated-domain structural input, not full-length membrane CD9 or its biological assembly."
  },
  {
    "id": "gsn",
    "name": "Gelsolin D187N second domain / Nb11",
    "pdb": "6H1F",
    "antigen": "B",
    "binder": "A",
    "seed": "Nb11",
    "kind": "experimental_cognate_complex",
    "note": "102-aa continuous observed isolated second domain of gelsolin D187N (source author numbering), not WT full-length gelsolin. Mutant was crystallized with stabilizing Nb11 without a deposited calcium ion; source thiocyanate is a crystallization species and is omitted. No physiological Ca-dependent actin-severing assembly/function is modeled. Nanobody terminal tag residues outside numbered domain explicitly omitted. Source D187N maps to UniProt P06396 D214N.",
    "binder_label_range": [
      3,
      128
    ]
  },
  {
    "id": "cfl1",
    "name": "Human cofilin-1 / transferred sybody B12",
    "pdb": "1Q8G",
    "antigen": "A",
    "reference": "9H1F",
    "reference_antigen": "A",
    "binder": "B",
    "seed": "Sybody B12",
    "kind": "cognate_vhh_pose_transferred",
    "note": "Complete 166-aa human cofilin-1 NMR model1 from 1Q8G. The 9H1F cofilin crystal has an internal gap and is not concatenated; its sybody B12 pose is rigidly transferred using identical aligned antigen C-alpha atoms. This composite is NOT an experimental complex or a binding-positive label; exact prepared construct binding is unknown. Actin/filament partners and cofilin activity are not assessed."
  },
  {
    "id": "il4ra",
    "name": "Human IL4Ralpha extracellular domain / HuNb103",
    "pdb": "8K4Q",
    "antigen": "A",
    "binder": "B",
    "seed": "HuNb103",
    "kind": "experimental_cognate_complex",
    "note": "198-aa continuous observed soluble IL4Ralpha extracellular construct and cognate HuNb103. Both extracellular subdomains retained, unresolved terminal residues omitted. Source N-linked sugars, membrane anchor and receptor signaling partners omitted; glycan-free AF3 protein-pair representation is not identical to native glycosylated receptor and is not a functional inhibition measurement. The deposited biological assembly contains two antigen/VHH pairs (tetramer); this input retains protein pair A/B only, with no cross-chain protein disulfide, so assembly-dependent avidity is not represented."
  }
]''')
STATE = ROOT/'targets/_validation/panel50-soluble-validation-20261003.json'
BATCH = ROOT/'targets/_msa/msa-panel50-soluble-20261003.json'
ARCHIVE = ROOT/'targets/_msa/msa-panel50-soluble-20261003.tar.gz'


def source(folder, pdb):
    path=folder/'sources'/f'{pdb}.cif'
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(urllib.request.urlopen(f'https://files.rcsb.org/download/{pdb}.cif',timeout=120).read())
    return path


def publish(value):
    state=json.loads(STATE.read_text()) if STATE.exists() else {'status':'in_progress','targets':[]}
    state['targets']=[x for x in state['targets'] if x['target']!=value['target']]+[value]
    state['status']='completed' if len(state['targets'])==len(PANEL) and all(x['validated'] for x in state['targets']) else 'in_progress'
    state['updated_at']=datetime.now(timezone.utc).isoformat()
    temporary=STATE.with_suffix('.tmp');save(temporary,state);temporary.replace(STATE)


def freeze_msa():
    query={str(101+i):[c['id'],seq(canonical(chain(source(ROOT/'targets'/c['id'],c['pdb']),c['antigen'])))] for i,c in enumerate(PANEL)}
    state=json.loads(BATCH.read_text()) if BATCH.exists() else {'service':'ColabFold public MMseqs2 API','mode':'all','database_release':'not exposed; raw archive frozen','queries':query,'polls':[]}
    if state['queries']!=query:raise ValueError('Existing MSA query definitions differ')
    def request(url, data=None):
        body=urllib.parse.urlencode(data).encode() if data else None
        return urllib.request.urlopen(url,body,timeout=180).read()
    if not state.get('ticket'):
        fasta=''.join(f'>{i}\n{s}\n' for i,(_,s) in query.items())
        state['ticket']=json.loads(request('https://api.colabfold.com/ticket/msa',{'q':fasta,'mode':'all'}));save(BATCH,state)
    ticket=state['ticket']['id'];endpoint=f'https://api.colabfold.com/result/download/{ticket}'
    if not ARCHIVE.exists():
        while True:
            poll=json.loads(request(f'https://api.colabfold.com/ticket/{ticket}'));poll['utc']=datetime.now(timezone.utc).isoformat();state['polls'].append(poll);save(BATCH,state)
            print('MSA',poll,flush=True)
            if poll['status']=='COMPLETE':break
            if poll['status'] in ('ERROR','MAINTENANCE','UNKNOWN'):raise RuntimeError(poll)
            time.sleep(20)
        ARCHIVE.write_bytes(request(endpoint))
    state.update(archive_file=str(ARCHIVE.relative_to(ROOT)),archive_sha256=sha(ARCHIVE));save(BATCH,state)
    with tarfile.open(ARCHIVE,'r:gz') as archive:
        member=next(x for x in archive.getmembers() if x.name.endswith('uniref.a3m'))
        records=archive.extractfile(member).read().decode().split('\x00')
    for q,(name,sequence) in query.items():
        hits=[r.strip()+'\n' for r in records if r.strip() and r.strip().splitlines()[0].split()[0]=='>'+q]
        if len(hits)!=1:raise ValueError(f'{name}: missing/ambiguous UniRef query record')
        text=hits[0];lines=text.splitlines();rows=[]
        for line in lines:
            if line.startswith('>'):rows.append('')
            elif line.strip():rows[-1]+=line.strip()
        if len(rows)<2 or rows[0]!=sequence:raise ValueError(f'{name}: invalid real MSA')
        folder=ROOT/'targets'/name;msa=folder/'target.a3m';provenance=folder/'msa-provenance.json'
        if msa.exists() and msa.read_text()!=text:raise ValueError(f'{name}: frozen MSA differs')
        if msa.exists() and provenance.exists():
            saved=json.loads(provenance.read_text())
            if saved['sha256']!=sha(msa) or saved['archive_sha256']!=sha(ARCHIVE):
                raise ValueError(f'{name}: frozen MSA provenance differs')
            continue
        msa.write_text(text)
        save(provenance,{'endpoint':endpoint,'service':'ColabFold MMseqs2 public API','mode':'all','paired':False,'templates':False,'query_length':len(sequence),'rows':len(rows),'unique_aligned_rows':len(set(rows)),'sha256':sha(msa),'archive_sha256':sha(ARCHIVE),'query_sha256':hashlib.sha256(sequence.encode()).hexdigest(),'source_query':int(q),'transformation':'select matching NUL-delimited UniRef A3M record; preserve lowercase insertions','database_release':'not exposed; alignment frozen by hash','retrieved_at':datetime.now(timezone.utc).isoformat(),'archive_file':str(ARCHIVE.relative_to(ROOT)),'batch_manifest':str(BATCH.relative_to(ROOT))})


def reference_annotation(path, source_chain, residues):
    """Audit deposited label->UniProt mapping without inventing residue identity."""
    data=MMCIF2Dict(path)
    reference=json.loads((path.parent/'uniprot.json').read_text())
    if reference['organism']['taxonId']!=9606:raise ValueError('Expected human antigen')
    canonical_sequence=reference['sequence']['value']
    segments=[]
    for i,chains in enumerate(data['_struct_ref_seq.pdbx_strand_id']):
        if source_chain not in chains.split(','):continue
        segments.append({key:data['_struct_ref_seq.'+key][i] for key in ('seq_align_beg','seq_align_end','db_align_beg','db_align_end','pdbx_db_accession')})
    mapped=[]
    for local,residue in enumerate(residues,1):
        position=None
        for segment in segments:
            lo,hi=int(segment['seq_align_beg']),int(segment['seq_align_end'])
            if lo<=residue.id[1]<=hi:
                if hi-lo!=int(segment['db_align_end'])-int(segment['db_align_beg']):
                    raise ValueError('Gapped database reference mapping needs explicit curation')
                position=int(segment['db_align_beg'])+residue.id[1]-lo
                break
        aa=AA[residue.resname]
        reference_aa=canonical_sequence[position-1] if position else None
        mapped.append({'position':local,'amino_acid':aa,'uniprot_position':position,'uniprot_amino_acid':reference_aa,'identity':aa==reference_aa if position else None})
    return {'uniprot_accession':reference['primaryAccession'],'organism_taxon_id':9606,'reference_sequence_sha256':hashlib.sha256(canonical_sequence.encode()).hexdigest(),'source_reference_segments':segments,'residue_mapping':mapped,'substitutions':[r for r in mapped if r['identity'] is False],'source_tag_or_unmapped_positions':[r['position'] for r in mapped if r['uniprot_position'] is None]}


def heavy_atom_completeness(*chains):
    sidechains={'A':'CB','R':'CB CG CD NE CZ NH1 NH2','N':'CB CG OD1 ND2','D':'CB CG OD1 OD2','C':'CB SG','Q':'CB CG CD OE1 NE2','E':'CB CG CD OE1 OE2','G':'','H':'CB CG ND1 CD2 CE1 NE2','I':'CB CG1 CG2 CD1','L':'CB CG CD1 CD2','K':'CB CG CD CE NZ','M':'CB CG SD CE','F':'CB CG CD1 CD2 CE1 CE2 CZ','P':'CB CG CD','S':'CB OG','T':'CB OG1 CG2','W':'CB CG CD1 CD2 NE1 CE2 CE3 CZ2 CZ3 CH2','Y':'CB CG CD1 CD2 CE1 CE2 CZ OH','V':'CB CG1 CG2'}
    result={}
    for current in chains:
        missing=[]
        for residue in current:
            expected=set(('N CA C O '+sidechains[AA[residue.resname]]).split())
            absent=sorted(expected-{a.name for a in residue})
            if absent:missing.append({'position':residue.id[1],'amino_acid':AA[residue.resname],'missing_atoms':absent})
        result[current.id]={'missing_heavy_atom_count':sum(len(r['missing_atoms']) for r in missing),'affected_residues':missing}
    return {'definition':'Canonical backbone and side-chain heavy atoms; optional terminal OXT excluded. No atoms are reconstructed during input preparation.','chains':result,'all_required_heavy_atoms_present':not any(x['missing_heavy_atom_count'] for x in result.values())}


def prepare(cfg):
    cfg=dict(cfg)
    name=cfg['id'];folder=ROOT/'targets'/name
    existing=STATE
    if existing.exists() and any(x['target']==name and x.get('validated') for x in json.loads(existing.read_text())['targets']):
        print(name,'already published; frozen inputs unchanged',flush=True);return
    path=source(folder,cfg['pdb']);source_rs=canonical(chain(path,cfg['antigen']))
    mapping=residue_map(path,cfg['antigen'],source_rs)
    rs=source_rs
    if cfg.get('auth_range'):
        low,high=cfg['auth_range'];rs=[r for r,m in zip(source_rs,mapping) if low<=int(m['source_auth_seq_id'])<=high]
    target_check=continuity(rs);target=normalized(rs,'A')
    reference_check=reference_annotation(path,cfg['antigen'],rs)
    refpath=source(folder,cfg.get('reference',cfg['pdb']));refchain=cfg.get('reference_antigen',cfg['antigen'])
    reference_rs=canonical(chain(refpath,refchain))
    partner=chain(refpath,cfg.get('binder',cfg.get('receptor')))
    hotspots,contacts=choose_hotspots(rs,reference_rs,partner)
    if cfg.get('binder'):
        seedpath=refpath;seedchain=cfg['binder'];seed_rs=canonical(partner)
        original_seed_rs=seed_rs
        if cfg.get('binder_label_range'):
            lower,upper=cfg['binder_label_range'];seed_rs=[r for r in seed_rs if lower<=r.id[1]<=upper]
    else:
        seed_target='egfr' if cfg['seed']=='7D12' else 'il1b'
        seedpath=ROOT/f'targets/{seed_target}/sources'/('4KRL.cif' if cfg['seed']=='7D12' else '5M2J.cif')
        seedchain='B' if cfg['seed']=='7D12' else 'D';seed_rs=canonical(chain(seedpath,seedchain))
    binder_check=continuity(seed_rs);binder=normalized(seed_rs,'B');sequence=seq(seed_rs)
    atom_check=heavy_atom_completeness(target,binder)
    if not atom_check['all_required_heavy_atoms_present']:
        counts={k:v['missing_heavy_atom_count'] for k,v in atom_check['chains'].items()}
        cfg['note']+=f' Source observed coordinates have missing canonical heavy atoms {counts}; see provenance for exact atoms. Backbone continuity does not imply an all-heavy-atom-complete design. Explicitly reconstruct and independently check missing atoms before using this seed as a full-atom design/reference for scoring; preserve the source seed unchanged and record the repair.'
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
        elif p.name.endswith('-entry.json'):url=f'https://data.rcsb.org/rest/v1/core/entry/{p.stem.split("-")[0]}'
        elif '-entity-' in p.stem:
            pdb,entity=p.stem.split('-entity-');url=f'https://data.rcsb.org/rest/v1/core/polymer_entity/{pdb}/{entity}'
        elif p.name=='source-binder-numbering.json':url=None
        elif p.name=='uniprot.json':url='https://rest.uniprot.org/uniprotkb/'+json.loads(p.read_text())['primaryAccession']+'.json'
        else:url=None
        local_sources.append({'path':str(p.relative_to(ROOT)),'url':url,'sha256':sha(p)})
    structure=MMCIF2Dict(path)
    exact=cfg['kind']=='experimental_cognate_complex'
    provenance={'source_pdb':cfg['pdb'],'source_chain':cfg['antigen'],'source_model':1,'source_method':structure.get('_exptl.method'),'source_title':structure.get('_struct.title'),'residue_mapping':residue_map(path,cfg['antigen'],rs),'binder_residue_mapping':residue_map(seedpath,seedchain,seed_rs),'antigen_continuity':target_check,'binder_continuity':binder_check,'seed_kind':cfg['kind'],'seed_scaffold':cfg['seed'],'seed_scaffold_source':str(seedpath.relative_to(ROOT)),'seed_scaffold_source_sha256':sha(seedpath),'seed_source_chain':seedchain,'seed_cysteine_count':sequence.count('C'),'seed_pose':pose,'hotspot_source':f'{cfg.get("reference",cfg["pdb"])} antigen {refchain}, partner {partner.id}; closest matched-residue heavy-atom contacts','hotspot_details':contacts,'prepared_seed_is_known_binder':exact,'structural_evidence':{'original_antigen_cognate_VHH_complex':bool(cfg.get('binder')),'exact_prepared_pair_retains_experimentally_observed_coordinates':exact,'note':'A crystal structure is structural support, not a recreated affinity, functional or biological-success measurement.'},'measurement_evidence':{'affinity_or_function_assay_performed':False,'experimental_positive_or_negative_label_assigned':False,'prepared_construct_binding_status':'structurally_observed_pair' if exact else 'unknown'},'limitations':cfg['note'],'source_files':local_sources,'seed_sha256':sha(folder/'seed-complex.pdb'),'target_sha256':sha(folder/'target.pdb'),'sequence_sha256':sha(folder/'antigen.fasta'),'numbering_sha256':sha(output/'numbering.json'),'source_cif_metadata':{k:v for k,v in structure.items() if k.startswith(('_struct_ref.','_struct_ref_seq.','_struct_ref_seq_dif.','_entity.','_entity_src_gen.','_pdbx_struct_assembly.','_pdbx_struct_assembly_gen.','_struct_conn.','_citation.'))},'binder_terminal_trimming':{'source_observed_sequence':seq(original_seed_rs),'retained_label_range':cfg.get('binder_label_range'),'submitted_sequence':sequence,'rule':'Explicit source terminal residues outside the single ANARCII-numbered VHH domain only; no internal residue omitted'},'coordinate_transformation':'Selected observed continuous canonical residues, original model 1, heavy atoms/selected altloc; no internal gap concatenation or invented coordinates; renumber A/B consecutively. See seed_pose for explicit crop/rigid transfer.'}
    distances=cdist(coords(list(target)),coords(list(binder)))
    provenance['prepared_cross_chain_geometry']={'minimum_heavy_atom_distance_angstrom':round(float(distances.min()),4),'atom_pairs_under_2_3_angstrom':int((distances<2.3).sum()),'is_scoring_gate':False}
    provenance['human_reference_annotation']=reference_check
    provenance['heavy_atom_completeness']=atom_check
    provenance['ready_as_unmodified_full_atom_scoring_reference']=atom_check['all_required_heavy_atoms_present']
    provenance['structural_evidence']['representation_note']='Retained selected protein atom coordinates only; source waters, crystallization species, glycans and unselected protein chains are absent. See explicit construct and assembly limitations; no exact-prepared biological positive label is assigned.'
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
    if '--msa' in sys.argv:freeze_msa()
    else:
        for cfg in PANEL:
            if len(sys.argv)==1 or cfg['id'] in sys.argv[1:]:prepare(cfg)
