"""Reproduce the 2026-10-02 input preparation; no prediction or reward calls.

Run with assets/envs/biology/bin/python targets/_prep/prepare_panel.py.
Source coordinates are downloaded only when absent, then frozen by SHA256.
"""
from pathlib import Path
import copy
import hashlib
import json
import itertools
import math
import subprocess
import sys
import urllib.request

import numpy as np
from Bio import Align
from Bio.Data.PDBData import protein_letters_3to1 as AA
from Bio.PDB import MMCIFParser, PDBParser, PDBIO, Structure, Model, Chain, Residue
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from scipy.spatial.distance import cdist
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
# A three-residue patch is only usable if a rigid unrelated scaffold docks on it without clashing while
# still touching it; how close together the three contacts must sit is a preparation choice, not evidence.
MIN_PATCH_SEPARATION = 3.5
MAX_PATCH_SPAN = 20.0
PANEL = [
    # id, name, coordinate PDB/chain, interface PDB/chain/partner, scaffold
    ('egfr', 'EGFR domain III', '4KRL', 'A', '4KRL', 'A', 'B', '7D12'),
    ('il6', 'IL6', '1IL6', 'A', '1P9M', 'B', 'C', 'VHH2'),
    ('il2', 'IL2 F42A', '1IRL', 'A', '2B5I', 'A', 'B', '7D12'),
    ('il13', 'IL13', '1IJZ', 'A', '3BPO', 'A', 'B', 'KN035'),
    ('il1b', 'IL1B', '1ITB', 'A', '1ITB', 'A', 'B', 'VHH2'),
    ('gmcsf', 'GM-CSF', '1CSG', 'A', None, None, None, '7D12'),
    ('il18', 'IL18', '3WO3', 'A', '3WO3', 'A', 'B', 'VHH2'),
    ('lif', 'LIF', '2Q7N', 'B', '2Q7N', 'B', 'A', '7D12'),
    ('il21', 'IL21', '2OQP', 'A', '3TGX', 'B', 'A', 'VHH2'),
    ('il22', 'IL22', '1M4R', 'A', '3DGC', 'L', 'R', 'VHH2'),
    ('il33', 'IL33', '2KLL', 'A', '4KC3', 'A', 'B', '7D12'),
    ('cd47', 'CD47 C15G extracellular domain', '2JJT', 'C', '2JJT', 'C', 'A', 'VHH2'),
]
NOTES = {
    'egfr': 'Isolated domain III (source author residues 307–511), not full membrane EGFR. Crystal 7D12 pose retained; unresolved terminal tag omitted. No glycan or membrane context.',
    'il6': 'Continuous observed 166-aa NMR construct; source terminal residues outside the observed construct omitted. Interface indices transferred from receptor complex 1P9M; NMR conformation is not that complex.',
    'il2': 'Experimental F42A mutant, not wild-type IL2; 133-aa NMR model 1. Interface indices transferred from wild-type receptor complex 2B5I; mutation may affect binding.',
    'il13': '113-aa NMR model 1, expression Met plus human UniProt P35225 residues 21–132; receptor-interface indices transferred from 3BPO. Not an experimental antibody complex.',
    'il1b': 'Mature 153-aa IL1B in receptor complex. Receptor excluded from two-chain design input.',
    'gmcsf': 'Continuous observed author residues 5–124 (120 aa); terminal unresolved residues omitted. Hotspots are a declared geometric surface-patch hypothesis, not experimentally validated binding hotspots.',
    'il18': '156-aa experimental construct; IL18R1 contact patch from the same crystal. Receptor excluded.',
    'lif': 'Human 180-aa LIF, crystal complex with mouse LIFR. Cross-species receptor interface is explicitly the site reference; receptor excluded.',
    'il21': '134-aa NMR model 1, expression Met plus human UniProt Q9HBE4 residues 23–155. Receptor site transferred by sequence alignment from 3TGX. Initial unrelated-scaffold pose may have zero CDR3/hotspot contacts; agents must explore pose as well as sequence.',
    'il22': 'Continuous observed 142-aa wild-type construct; terminal unresolved residues omitted. IL22R1 interface transferred from 3DGC.',
    'il33': '161-aa NMR model 1, expression Gly plus human UniProt O95760 residues 111–270. IL1RL1/ST2 interface transferred from 4KC3; construct contains an N-terminal extension.',
    'cd47': 'Isolated 114-aa Ig-like extracellular domain with C15G (UniProt C33G), not wild-type full-length membrane CD47. SIRPalpha contact patch; glycans, transmembrane domains and membrane excluded.',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def source(folder, pdb):
    path = folder / 'sources' / f'{pdb}.cif'
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        alternatives = [ROOT / 'targets' / x[0] / 'sources' / f'{pdb}.cif' for x in PANEL]
        alternatives += [Path('/tmp/kangti-source-cif') / f'{pdb}.cif', Path('/tmp/kangti-extra-antigen-sources') / f'{pdb}.cif']
        found = next((p for p in alternatives if p.exists()), None)
        path.write_bytes(found.read_bytes() if found else urllib.request.urlopen(f'https://files.rcsb.org/download/{pdb}.cif', timeout=90).read())
    return path


def chain(path, label):
    parser = PDBParser(QUIET=True) if path.suffix == '.pdb' else MMCIFParser(QUIET=True, auth_residues=False)
    return parser.get_structure('source', path)[0][label]


def canonical(c):
    return [r for r in c if r.id[0] == ' ' and r.resname in AA]


def seq(rs):
    return ''.join(AA[r.resname] for r in rs)


def normalized(rs, label):
    c = Chain.Chain(label)
    for i, r in enumerate(rs, 1):
        n = Residue.Residue((' ', i, ' '), r.resname, ' ')
        for atom in r:
            if atom.element not in ('H', 'D'):
                a = (atom.selected_child if atom.is_disordered() else atom).copy()
                a.set_altloc(' ')
                a.disordered_flag = 0
                n.add(a)
        c.add(n)
    return c


def coords(rs):
    return np.array([a.coord for r in rs for a in r if a.element not in ('H', 'D')])


def write_pdb(path, *chains):
    st = Structure.Structure('prepared')
    m = Model.Model(0)
    st.add(m)
    for c in chains:
        m.add(copy.deepcopy(c))
    io = PDBIO()
    io.set_structure(st)
    io.save(str(path))


def align_mapping(target, reference):
    aligner = Align.PairwiseAligner(mode='global', match_score=3, mismatch_score=-2, open_gap_score=-8, extend_gap_score=-.5)
    aln = aligner.align(seq(target), seq(reference))[0]
    return {b: a for (a0, a1), (b0, b1) in zip(*aln.aligned) for a, b in zip(range(a0, a1), range(b0, b1))}


def interface_candidates(rs, ref, partner):
    """Real interface contacts of the reference complex, as (distance, rs index, ref index)."""
    mapping = align_mapping(rs, ref)
    pxyz = coords(canonical(partner))
    candidates = []
    for j, r in enumerate(ref):
        if j in mapping and AA[r.resname] == AA[rs[mapping[j]].resname]:
            d = float(cdist(coords([r]), pxyz).min())
            if d <= 4.0:
                candidates.append((d, mapping[j], j))
    return candidates


def hotspot_alternatives(rs, ref, partner, exclude, min_separation=MIN_PATCH_SEPARATION, max_span=MAX_PATCH_SPAN):
    """Other equally real contact triples, most compact first.

    A declared patch is only usable if a rigid scaffold can be docked on it without clashing, and the
    closest three contacts are not always the dockable ones. Every triple yielded here is drawn from the
    same matched interface contacts as choose_hotspots (heavy-atom distance <= 4 A to the experimental
    partner), so switching between them changes the geometry, never the interface evidence.
    """
    candidates = interface_candidates(rs, ref, partner)
    ranked = []
    for combo in itertools.combinations(candidates, 3):
        ca = [rs[i[1]]['CA'].coord for i in combo]
        spans = [float(np.linalg.norm(a - b)) for a, b in itertools.combinations(ca, 2)]
        if min(spans) < min_separation or max(spans) > max_span:
            continue
        ranked.append(((round(max(spans), 3), round(sum(spans), 3), round(sum(c[0] for c in combo), 3)), combo))
    ranked.sort(key=lambda item: (item[0], [c[1] for c in item[1]]))
    for _, combo in ranked:
        positions = [i + 1 for _, i, _ in combo]
        if sorted(positions) == sorted(exclude):
            continue
        yield positions, [{'position': i + 1, 'amino_acid': AA[rs[i].resname], 'reference_label_seq_id': ref[j].id[1],
                           'minimum_partner_heavy_atom_distance_angstrom': round(d, 4)} for d, i, j in combo]


def choose_hotspots(rs, ref, partner):
    candidates = interface_candidates(rs, ref, partner)
    candidates.sort()
    selected = []
    for item in candidates:
        ca = rs[item[1]]['CA'].coord
        if not selected or (min(np.linalg.norm(ca-rs[x[1]]['CA'].coord) for x in selected) >= 4 and np.linalg.norm(ca-rs[selected[0][1]]['CA'].coord) <= 18):
            selected.append(item)
        if len(selected) == 3:
            break
    if len(selected) < 3:
        raise ValueError(f'Not enough matched interface residues: {selected}')
    return [i+1 for _, i, _ in selected], [{'position': i+1, 'amino_acid': AA[rs[i].resname], 'reference_label_seq_id': ref[j].id[1], 'minimum_partner_heavy_atom_distance_angstrom': round(d, 4)} for d, i, j in selected]


def surface_hotspots(rs):
    # For GM-CSF only: predeclared heuristic exposed patch, not a measured epitope.
    from Bio.PDB.SASA import ShrakeRupley
    temp = normalized(rs, 'A')
    ShrakeRupley(n_points=240).compute(temp, level='R')
    exposed = sorted(list(temp), key=lambda r: r.sasa, reverse=True)
    anchor = exposed[0]
    nearby = sorted((r for r in exposed[1:] if r.sasa > 25 and 4 <= np.linalg.norm(r['CA'].coord-anchor['CA'].coord) <= 12), key=lambda r: r.sasa, reverse=True)
    chosen = [anchor] + nearby[:2]
    return [r.id[1] for r in chosen], [{'position':r.id[1], 'amino_acid':AA[r.resname], 'sasa_angstrom2':round(r.sasa, 3)} for r in chosen]


def rotation(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); s = np.linalg.norm(v); c = np.dot(a, b)
    if s < 1e-9:
        if c > 0:
            return np.eye(3)
        axis = np.cross(a, np.eye(3)[np.argmin(np.abs(a))])
        axis /= np.linalg.norm(axis)
        return 2*np.outer(axis,axis)-np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k * ((1-c)/(s*s))


def place(target, binder, hotspots, cdr3, laterals=((0.0, 0.0),)):
    """Rigid placement of a scaffold so that its CDR3 tip sits on the declared patch.

    laterals are extra (tangent, bitangent) in-plane translations of the anchor, tried on top of the
    rotation/tilt/radial grid. The default is the original single-anchor search; wider sets let a caller
    that has already failed concede that the CDR3 tip does not have to sit exactly on the patch centroid.
    """
    atoms = list(binder.get_atoms()); xyz = np.array([a.coord for a in atoms])
    cxyz = coords([binder[i] for i in cdr3])
    tip = cxyz.mean(0); body = xyz.mean(0)
    patch = coords([target[i] for i in hotspots]).mean(0)
    outward = patch - coords(list(target)).mean(0); outward /= np.linalg.norm(outward)
    base = rotation(tip-body, -outward)
    tx = coords(list(target)); hx = coords([target[i] for i in hotspots])
    tree = cKDTree(tx)
    tangent = np.cross(outward, np.eye(3)[np.argmin(np.abs(outward))])
    tangent /= np.linalg.norm(tangent)
    bitangent = np.cross(outward, tangent)
    ci = [i for i,a in enumerate(atoms) if a.get_parent().id[1] in cdr3]
    best = None
    for angle in range(0, 360, 30):
        t = math.radians(angle); v = outward
        k = np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
        twist = np.eye(3)*math.cos(t) + (1-math.cos(t))*np.outer(v,v) + math.sin(t)*k
        for tilt in (0,30,-30,60,-60):
            t = math.radians(tilt); v=tangent
            k = np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
            tilt_matrix = np.eye(3)*math.cos(t)+(1-math.cos(t))*np.outer(v,v)+math.sin(t)*k
            for offset in (3.5,5,7,9,11,13,15,17,19,21,23,25):
                for lateral_tangent, lateral_bitangent in laterals:
                    trial = (xyz-tip) @ (twist@tilt_matrix@base).T + patch + offset*outward + lateral_tangent*tangent + lateral_bitangent*bitangent
                    h = cdist(hx, trial[ci])
                    clashes = sum(len(neighbors) for neighbors in tree.query_ball_point(trial,2.3))
                    contacts = int((h < 5.3).sum())
                    rank = (clashes, -contacts, float(h.min()))
                    if best is None or rank < best[0]: best=(rank,trial,angle,offset,tilt,lateral_tangent,lateral_bitangent)
    if best[0][0]:
        raise ValueError(f'No clash-free scaffold placement found ({best[0]}); revise preparation explicitly')
    for atom, p in zip(atoms, best[1]): atom.set_coord(p)
    return {'method':'rigid optional scaffold placement using fixed contact patch; rotation/tilt/offset grid; no sequence optimization or AF3', 'anchor_positions':hotspots, 'rotation_degrees':best[2], 'tilt_degrees':best[4], 'radial_offset_angstrom':best[3], 'lateral_offset_angstrom':[best[5], best[6]], 'atom_pairs_under_2_3A':best[0][0], 'cdr3_hotspot_atom_pairs_under_5_3A':-best[0][1], 'cdr3_hotspot_minimum_distance_angstrom':round(best[0][2],4), 'binding_evidence':False, 'reward_used':False}


def prepare(entry):
    name, title, pdb, c, rpdb, rc, pc, scaffold = entry
    folder = ROOT/'targets'/name
    folder.mkdir(parents=True,exist_ok=True)
    path = source(folder,pdb); original = chain(path,c); rs=canonical(original)
    if len(rs) != len([r for r in original if r.id[0]==' ']): raise ValueError('Noncanonical antigen')
    if any(b.id[1]!=a.id[1]+1 for a,b in zip(rs,rs[1:])): raise ValueError(f'{name}: internal sequence gap')
    if any(not all(x in r for x in ('N','CA','C','O')) for r in rs): raise ValueError(f'{name}: missing backbone')
    max_cn=max(float(np.linalg.norm(a['C'].coord-b['N'].coord)) for a,b in zip(rs,rs[1:]))
    if max_cn>2: raise ValueError(f'{name}: peptide break {max_cn}')
    target=normalized(rs,'A')
    if rpdb:
        refpath=source(folder,rpdb)
        hotspots,details=choose_hotspots(rs,canonical(chain(refpath,rc)),chain(refpath,pc))
    else: hotspots,details=surface_hotspots(rs)
    if scaffold=='7D12':
        spath=source(folder,'4KRL'); binder=normalized(canonical(chain(spath,'B')),'B'); seed_chain='B'
    elif scaffold=='VHH2':
        spath=source(folder,'5M2J'); binder=normalized(canonical(chain(spath,'D')),'B'); seed_chain='D'
    else:
        spath=ROOT/'targets/pdl1/seed-complex.pdb'; binder=normalized(canonical(chain(spath,'B')),'B'); seed_chain='B'
    sequence=seq(list(binder))
    spec=json.loads((ROOT/'targets/pdl1/target.json').read_text())
    item={'id':f'{name}-vhh-exploration','antigen_id':name,'name':title,'pdb_id':pdb,'sequence_file':f'targets/{name}/antigen.fasta','structure_file':f'targets/{name}/seed-complex.pdb','chain_sequences':{'A':seq(rs)},'binder_chain':'B','seed_binder_sequence':sequence,'cdr_positions':[],'cdr3_positions':[],'hotspot_chain':'A','hotspots':hotspots}
    spec['targets']=[item]
    protocol=spec['measurement_protocol']
    protocol.update(scope=f'{title}: declared single-chain construct, exploratory VHH design', msa_mode='none', protocol_status='research_candidate_no_msa', note='Explicit initial no-MSA protocol; no silent fallback. Same 15 formulas/thresholds as pdl1-v2; cross-target use is not experimentally calibrated.', buckets=[next(x for x in (256,384,512,640,768,1024) if x>=len(rs)+len(sequence))])
    protocol.pop('target_msa',None)
    spec['reward_version']=f'germinal-af3-{name}-no-msa-screening-20261002'
    msa, msa_provenance = folder/'target.a3m', folder/'msa-provenance.json'
    if msa.exists() != msa_provenance.exists():
        raise ValueError(f'{name}: MSA and provenance must both exist or both be absent')
    if msa.exists():
        recorded = json.loads(msa_provenance.read_text())
        if sha(msa) != recorded['sha256']:
            raise ValueError(f'{name}: frozen MSA checksum mismatch')
        protocol.update(msa_mode='target', protocol_status='research_candidate_target_msa', target_msa={'path':str(msa.relative_to(ROOT)), 'sha256':sha(msa)}, note='Frozen target-only UniRef MSA, no binder/paired MSA or templates. Same 15 formulas/thresholds as pdl1-v2; cross-target use is not experimentally calibrated.')
        spec['reward_version']=f'germinal-af3-{name}-target-msa-screening-20261002'
        sys.path.insert(0,str(ROOT/'src'))
        from biology.predict import prediction_input
        prediction_input(ROOT,protocol,item,{'sequence':sequence})
    if not (folder/'target.json').exists():
        save(folder/'target.json',spec)
    output=folder/'numbering'
    if not output.exists():
        subprocess.run([sys.executable,str(ROOT/'src/tools.py'),'--target',name,'--workspace',str(ROOT),'number','--sequence',sequence,'--output',str(output.relative_to(ROOT))],cwd=ROOT,check=True,stdout=subprocess.DEVNULL)
    numbered=json.loads((output/'numbering.json').read_text())
    if ''.join(aa for _,aa in numbered['raw']['numbering'] if aa!='-') != sequence:
        raise ValueError(f'{name}: saved numbering belongs to a different seed; regenerate numbering explicitly')
    item.update({k:numbered[k] for k in ('cdr_positions','cdr3_positions')})
    if name=='egfr': pose={'method':'experimental 4KRL antigen/VHH coordinates; original rigid pose retained','binding_evidence':True,'reward_used':False}
    else: pose=place(target,binder,hotspots,item['cdr3_positions'])
    write_pdb(folder/'target.pdb',target)
    write_pdb(folder/'seed-complex.pdb',target,binder)
    (folder/'antigen.fasta').write_text(f'>{name}|{pdb}|source_chain_{c}|observed_continuous_construct\n{seq(rs)}\n')
    mapping=[]
    cif=MMCIF2Dict(path)
    authmap={}
    for ac,ls,ar,ins in zip(cif['_atom_site.auth_asym_id'],cif['_atom_site.label_seq_id'],cif['_atom_site.auth_seq_id'],cif['_atom_site.pdbx_PDB_ins_code']):
        if ac==c and ls not in ('.','?'): authmap[int(ls)]=(ar,ins)
    for i,r in enumerate(rs,1):
        auth,ins=authmap[r.id[1]]
        mapping.append({'position':i,'amino_acid':AA[r.resname],'source_label_seq_id':r.id[1],'source_auth_seq_id':auth,'source_insertion_code':ins})
    used = {pdb, rpdb, {'7D12':'4KRL', 'VHH2':'5M2J', 'KN035':None}[scaffold]}
    provenance={'antigen':name,'source_pdb':pdb,'source_chain':c,'source_model':1,'source_method':cif.get('_exptl.method'), 'source_title':cif.get('_struct.title'), 'residue_mapping':mapping,'maximum_adjacent_C_N_distance_angstrom':round(max_cn,4),'internal_missing_residues':0,'hotspot_source':f'{rpdb} antigen {rc} / partner {pc}; matched residues transferred by sequence alignment' if rpdb else 'geometric exposed-patch hypothesis; no binding evidence','hotspot_details':details,'seed_scaffold':scaffold,'seed_scaffold_chain':seed_chain,'seed_scaffold_source':str(spath.relative_to(ROOT)),'seed_scaffold_source_sha256':sha(spath),'seed_cysteine_count':sequence.count('C'),'seed_pose':pose,'prepared_seed_is_known_binder':name=='egfr','limitations':NOTES[name],'coordinate_transformation':'model 1; canonical observed continuous residues; remove nonprotein and hydrogens; select deposited alternate conformer; renumber consecutive A and B; no filling/deleting internal gaps','seed_sha256':sha(folder/'seed-complex.pdb'),'target_sha256':sha(folder/'target.pdb'),'sequence_sha256':sha(folder/'antigen.fasta'),'numbering_sha256':sha(output/'numbering.json'),'source_files':[{'path':str(p.relative_to(ROOT)),'url':f'https://files.rcsb.org/download/{p.stem}.cif','sha256':sha(p)} for p in sorted((folder/'sources').glob('*.cif')) if p.stem in used]}
    if scaffold=='VHH2': provenance['scaffold_annotation_note']='5M2J title and primary publication DOI 10.3389/fimmu.2017.00867 identify llama VHH2. RCSB polymer entity description incorrectly says human Anti-(ED-B) scFV; retained as an explicit metadata conflict, not evidence of target binding.'
    item['input_provenance']=provenance
    item['constraints']='Fixed antigen A sequence and hotspot patch. Submit a canonical single IMGT-numberable VHH B in a complete A/B design. '+('Seed is experimental EGFR-bound 7D12, without a claim that this screening protocol is calibrated.' if name=='egfr' else f'Initial {scaffold} B is an optional unrelated scaffold, NOT a known binder to {title}; its pose was prepared geometrically and has no binding evidence.')+' Independently explore sequence, backbone and pose; no fixed mutation count or CDR-only restriction. Do not optimize submitted coordinates against AF3 output to game sc_rmsd. '+NOTES[name]
    save(folder/'target.json',spec)
    save(folder/'provenance.json',provenance)
    (folder/'README.md').write_text(f'# {title}\n\n{NOTES[name]}\n\nAntigen: {pdb} chain {c}, model 1; {len(rs)} continuous residues, mapped in `provenance.json`. Hotspots (new chain A numbering): {hotspots}.\n\nSeed: {scaffold}, {len(sequence)} residues, {sequence.count("C")} cysteines. '+('The experimental EGFR-bound pose is retained.' if name=='egfr' else 'This is an unrelated scaffold in a prepared pose, not evidence of binding to this target.')+'\n\nSources and hashes, chain numbering, interface mapping and preparation limitations are frozen in `provenance.json`. No prediction or reward was run during preparation. Protocol/MSA status is authoritative in `target.json`.\n')
    print(name,len(rs),len(sequence),hotspots,flush=True)


if __name__=='__main__':
    for entry in PANEL:
        if len(sys.argv)==1 or entry[0] in sys.argv[1:]: prepare(entry)
