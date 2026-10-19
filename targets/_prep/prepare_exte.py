"""Prepare panel-expansion wave E (16 human antigens: 0 with a deposited experimental single-domain binder complex, 16 with an experimentally observed antibody/partner interface and an unrelated-scaffold seed).

Run with assets/envs/biology/bin/python targets/_prep/prepare_exte.py [target ...].
Use --msa once to retrieve/freeze this wave's target-only UniRef batch (default: all).
Never predicts/scores. Published targets are immutable; incomplete inputs are not queue eligible.

Entries carrying a "binder" key keep the deposited experimental single-domain binder as chain B in its
observed pose. All other entries keep only the deposited antigen coordinates in chain A (observed residues
only; unobserved internal gaps stay explicit physical breaks and are never re-joined); their observed
interface partner defines the contact patch only and is NOT used as chain B, whose unrelated single-domain
scaffold is placed geometrically on that patch. No binding between such a scaffold and the antigen is
measured or claimed. Per-entry "note" states whether the interface reference is an antibody or a different
experimental partner and whether the hotspot is therefore a real antibody epitope.
"""
from pathlib import Path
import copy, hashlib, json, re, subprocess, sys, tarfile, time, urllib.request, urllib.parse
from datetime import datetime, timezone
import numpy as np
from prepare_panel import (ROOT, sha, save, chain, canonical, seq, normalized, write_pdb,
                           align_mapping, choose_hotspots, place, coords, cdist, MMCIF2Dict, AA)
from prepare_extension import continuity, residue_map
from prepare_panel50_soluble import heavy_atom_completeness

WAVE = 'e'
DATE = '20261016'
STATE = ROOT / 'targets/_validation/panel-exte-validation-20261016.json'
BATCH = ROOT / 'targets/_msa/msa-panel-exte-20261016.json'
ARCHIVE = ROOT / 'targets/_msa/msa-panel-exte-20261016.tar.gz'

SEEDS = {"7D12": ["targets/egfr/sources/4KRL.cif", "B"], "VHH2": ["targets/il1b/sources/5M2J.cif", "D"]}

PANEL = json.loads(r'''
[
 {
  "id": "fgfr4",
  "name": "Fibroblast growth factor receptor 4",
  "pdb": "9TVR",
  "antigen": "F",
  "receptor": "E",
  "ag_id": "9TVR_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 65,
  "note": "93-residue observed construct of Fibroblast growth factor receptor 4 (UniProt P22455) from PDB 9TVR auth chain F; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain E, 213 aa, Fab/Fv; 65 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "ca12",
  "name": "Carbonic anhydrase 12",
  "pdb": "6RPS",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "6RPS_3",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 121,
  "note": "262-residue observed construct of Carbonic anhydrase 12 (UniProt O43570) from PDB 6RPS auth chain A; continuous observed chain. The deposited partner (auth chain H, 217 aa, Fab/Fv; 121 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "itgal",
  "name": "Integrin alpha-L",
  "pdb": "3HI6",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "3HI6_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 119,
  "note": "180-residue observed construct of Integrin alpha-L (UniProt P20701) from PDB 3HI6 auth chain A; continuous observed chain. The deposited partner (auth chain H, 213 aa, Fab/Fv; 119 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "ncf2",
  "name": "Neutrophil cytosol factor 2",
  "pdb": "8WEJ",
  "antigen": "D",
  "receptor": "B",
  "ag_id": "8WEJ_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "obligate_oxidase_partner",
  "contacts": 226,
  "note": "219-residue observed construct of Neutrophil cytosol factor 2 (UniProt P19878) from PDB 8WEJ auth chain D; continuous observed chain. No antibody in this entry contacts NCF2: the deposited 7D5 Fab (chains H/L) contacts the Cytochrome b-245 heavy chain (CYBB) only, with zero contacts to NCF2. The interface reference used here is therefore the experimentally observed NCF2/CYBB (phagocyte oxidase) interface, auth chain B, 569 aa, 226 heavy-atom contacts <4 A; this is a real protein-protein interface, NOT an antibody epitope, and the trimerised membrane subunit is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on that patch; its binding to this antigen is unknown and is not claimed.",
  "partner_is_antibody": false,
  "hotspot_basis": "experimental_partner_interface_not_antibody_epitope"
 },
 {
  "id": "klk5",
  "name": "Kallikrein-5",
  "pdb": "7U5B",
  "antigen": "I",
  "receptor": "H",
  "ag_id": "7U5B_1",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 96,
  "note": "149-residue observed construct of Kallikrein-5 (UniProt Q9Y337) from PDB 7U5B auth chain I; 7 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 218 aa, Fab/Fv; 96 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "cxcl8",
  "name": "Interleukin-8",
  "pdb": "6WZM",
  "antigen": "F",
  "receptor": "C",
  "ag_id": "6WZM_1",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 114,
  "note": "65-residue observed construct of Interleukin-8 (UniProt P10145) from PDB 6WZM auth chain F; continuous observed chain. The deposited partner (auth chain C, 224 aa, Fab/Fv; 114 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed. Short observed construct (65 aa); the rest of the protein is not modelled in this entry."
 },
 {
  "id": "tgfb3",
  "name": "Transforming growth factor beta-3 proprotein",
  "pdb": "3EO1",
  "antigen": "C",
  "receptor": "B",
  "ag_id": "3EO1_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 41,
  "note": "112-residue observed construct of Transforming growth factor beta-3 proprotein (UniProt P10600) from PDB 3EO1 auth chain C; continuous observed chain. The deposited partner (auth chain B, 216 aa, Fab/Fv; 41 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "cd3e",
  "name": "T-cell surface glycoprotein CD3 epsilon chain",
  "pdb": "1XIW",
  "antigen": "E",
  "receptor": "H",
  "ag_id": "1XIW_4",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 112,
  "note": "87-residue observed construct of T-cell surface glycoprotein CD3 epsilon chain (UniProt P07766) from PDB 1XIW auth chain E; continuous observed chain. The deposited partner (auth chain H, 122 aa, Fab/Fv; 112 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "lamp1",
  "name": "Lysosome-associated membrane glycoprotein 1",
  "pdb": "8ATH",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "8ATH_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 111,
  "note": "168-residue observed construct of Lysosome-associated membrane glycoprotein 1 (UniProt P11279) from PDB 8ATH auth chain A; continuous observed chain. The deposited partner (auth chain H, 208 aa, Fab/Fv; 111 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "itgb8",
  "name": "Integrin beta-8",
  "pdb": "9IND",
  "antigen": "B",
  "receptor": "H",
  "ag_id": "9IND_1",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 85,
  "note": "347-residue observed construct of Integrin beta-8 (UniProt P26012) from PDB 9IND auth chain B; 1 unobserved internal gap kept as an explicit physical break, never re-joined or filled. The deposited partner is the 130H2 Fab: heavy chain H (119 aa, 85 heavy-atom contacts <4 A with the antigen) and light chain L (104 aa, 91 contacts) both contact beta-8 between residues 52 and 134; chain H is used as the interface reference. The obligate integrin alpha-V subunit (auth chain A, 440 aa, 208 contacts) is the physiological heterodimer partner and is not used. The initial seed is the unrelated scaffold VHH2 placed geometrically on the Fab contact patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "mstn",
  "name": "Growth/differentiation factor 8",
  "pdb": "6UMX",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "6UMX_3",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 103,
  "note": "279-residue observed construct of Growth/differentiation factor 8 (UniProt O14793) from PDB 6UMX auth chain A; 4 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 226 aa, Fab/Fv; 103 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "il7r",
  "name": "Interleukin-7 receptor subunit alpha",
  "pdb": "6P67",
  "antigen": "G",
  "receptor": "L",
  "ag_id": "6P67_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 67,
  "note": "195-residue observed construct of Interleukin-7 receptor subunit alpha (UniProt P16871) from PDB 6P67 auth chain G; continuous observed chain. The deposited partner (auth chain L, 213 aa, Fab/Fv; 67 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "jag1",
  "name": "Protein jagged-1",
  "pdb": "5BO1",
  "antigen": "B",
  "receptor": "H",
  "ag_id": "5BO1_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 89,
  "note": "150-residue observed construct of Protein jagged-1 (UniProt P78504) from PDB 5BO1 auth chain B; continuous observed chain. The deposited partner (auth chain H, 213 aa, Fab/Fv; 89 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "met",
  "name": "Hepatocyte growth factor receptor",
  "pdb": "5LSP",
  "antigen": "P",
  "receptor": "S",
  "ag_id": "5LSP_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 97,
  "note": "222-residue observed construct of Hepatocyte growth factor receptor (UniProt P08581) from PDB 5LSP auth chain P; continuous observed chain. The deposited partner (auth chain S, 216 aa, Fab/Fv; 97 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "il5",
  "name": "Interleukin-5",
  "pdb": "9GVN",
  "antigen": "B",
  "receptor": "C",
  "ag_id": "9GVN_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 90,
  "note": "112-residue observed construct of Interleukin-5 (UniProt P05113) from PDB 9GVN auth chain B; continuous observed chain. The deposited partner (auth chain C, 217 aa, Fab/Fv; 90 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "f7",
  "name": "Coagulation factor VII",
  "pdb": "8CN9",
  "antigen": "R",
  "receptor": "Q",
  "ag_id": "8CN9_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 55,
  "note": "249-residue observed construct of Coagulation factor VII (UniProt P08709) from PDB 8CN9 auth chain R; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain Q, 216 aa, Fab/Fv; 55 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 }
]
''')


def trim_binder(seed_rs, motif=None):
    """Drop expression tags/extra residues outside the single IMGT VHH domain boundary."""
    s = seq(seed_rs)
    ends = [m.end() for m in re.finditer(motif or r'WG[QK]G[TQ]?[A-Z]VTVS[S]?', s)]
    end = ends[-1] if ends else len(s)
    start = 1 if (s[:1] == 'M' and re.match(r'[QEAD]VQL|QVQL|QLVE|QLQA|AVQL|VQLQ|LQLV', s[1:6])) else 0
    return seed_rs[start:end]


def source(folder, pdb):
    path = folder / 'sources' / f'{pdb}.cif'
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(f'https://files.rcsb.org/download/{pdb}.cif', timeout=120).read())
    return path


def seed_source(scaffold):
    """Unrelated single-domain scaffold already frozen in this project (never claimed to bind)."""
    path = ROOT / SEEDS[scaffold][0]
    if not path.exists():
        raise ValueError(f'{scaffold}: scaffold source missing at {path}')
    return path, SEEDS[scaffold][1]


def construct_continuity(rs):
    """Backbone must be complete; unobserved internal gaps stay as explicit, un-joined breaks."""
    if any(not all(a in r for a in ('N', 'CA', 'C', 'O')) for r in rs):
        raise ValueError('Incomplete backbone')
    ids = [r.id[1] for r in rs]
    jumps = [(a, b) for a, b in zip(ids, ids[1:]) if b != a + 1]
    distances = [float(np.linalg.norm(a['C'].coord - b['N'].coord)) for a, b in zip(rs, rs[1:])]
    breaks = []
    for after, resume in jumps:
        i = ids.index(after)
        breaks.append({'after_new_position': i + 1, 'source_label_seq_ids': [after, resume],
                       'C_N_distance_angstrom': round(distances[i], 4)})
    return {'continuous': not jumps, 'residues': len(rs),
            'internal_missing_residues': sum(b - a - 1 for a, b in jumps),
            'internal_break_count': len(jumps), 'breaks': breaks,
            'min_adjacent_C_N_angstrom': round(min(distances), 4) if distances else None,
            'max_adjacent_C_N_angstrom': round(max(distances), 4) if distances else None,
            'note': 'Unobserved internal loops retained as explicit physical breaks in one chain; segments are not re-joined and no coordinates are invented.'}


def freeze_msa():
    query = {}
    for i, cfg in enumerate(PANEL):
        folder = ROOT / 'targets' / cfg['id']
        path = source(folder, cfg['pdb'])
        rs = canonical(chain(path, cfg['antigen']))
        query[str(101 + i)] = [cfg['id'], seq(rs)]
    state = json.loads(BATCH.read_text()) if BATCH.exists() else {'wave': WAVE, 'service': 'ColabFold public MMseqs2 API', 'mode': 'all', 'database_release': 'not exposed; raw archive frozen', 'queries': query, 'polls': []}
    if state['queries'] != query:
        raise ValueError('Existing MSA query definitions differ')
    def request(url, data=None):
        body = urllib.parse.urlencode(data).encode() if data else None
        return urllib.request.urlopen(url, body, timeout=180).read()
    if not state.get('ticket'):
        fasta = ''.join(f'>{i}\n{s}\n' for i, (_, s) in query.items())
        state['ticket'] = json.loads(request('https://api.colabfold.com/ticket/msa', {'q': fasta, 'mode': 'all'}))
        save(BATCH, state)
    ticket = state['ticket']['id']
    endpoint = f'https://api.colabfold.com/result/download/{ticket}'
    if not ARCHIVE.exists():
        while True:
            poll = json.loads(request(f'https://api.colabfold.com/ticket/{ticket}'))
            poll['utc'] = datetime.now(timezone.utc).isoformat()
            state['polls'].append(poll)
            save(BATCH, state)
            print('MSA', poll, flush=True)
            if poll['status'] == 'COMPLETE':
                break
            if poll['status'] in ('ERROR', 'MAINTENANCE', 'UNKNOWN'):
                raise RuntimeError(poll)
            time.sleep(20)
        ARCHIVE.write_bytes(request(endpoint))
    state.update(archive_file=str(ARCHIVE.relative_to(ROOT)), archive_sha256=sha(ARCHIVE))
    save(BATCH, state)
    with tarfile.open(ARCHIVE, 'r:gz') as tar:
        member = next(x for x in tar.getmembers() if x.name.endswith('uniref.a3m'))
        records = tar.extractfile(member).read().decode().split('\x00')
    for q, (name, sequence) in query.items():
        hits = [r.strip() + '\n' for r in records if r.strip() and r.strip().splitlines()[0].split()[0] == '>' + q]
        if len(hits) != 1:
            raise ValueError(f'{name}: missing/ambiguous UniRef query record')
        text = hits[0]
        rows = []
        for line in text.splitlines():
            if line.startswith('>'):
                rows.append('')
            elif line.strip():
                rows[-1] += line.strip()
        if len(rows) < 2 or rows[0] != sequence:
            raise ValueError(f'{name}: invalid real MSA')
        folder = ROOT / 'targets' / name
        folder.mkdir(parents=True, exist_ok=True)
        msa = folder / 'target.a3m'
        provenance = folder / 'msa-provenance.json'
        if msa.exists() and msa.read_text() != text:
            raise ValueError(f'{name}: frozen MSA differs')
        if msa.exists() and provenance.exists():
            saved = json.loads(provenance.read_text())
            if saved['sha256'] != sha(msa) or saved['archive_sha256'] != sha(ARCHIVE):
                raise ValueError(f'{name}: frozen MSA provenance differs')
            continue
        msa.write_text(text)
        save(provenance, {'endpoint': endpoint, 'service': 'ColabFold MMseqs2 public API', 'mode': 'all', 'paired': False,
                          'templates': False, 'query_length': len(sequence), 'rows': len(rows),
                          'unique_aligned_rows': len(set(rows)), 'sha256': sha(msa), 'archive_sha256': sha(ARCHIVE),
                          'query_sha256': hashlib.sha256(sequence.encode()).hexdigest(), 'source_query': int(q),
                          'transformation': 'select matching NUL-delimited UniRef A3M record; preserve lowercase insertions',
                          'database_release': 'not exposed; alignment frozen by hash',
                          'retrieved_at': datetime.now(timezone.utc).isoformat(),
                          'archive_file': str(ARCHIVE.relative_to(ROOT)), 'batch_manifest': str(BATCH.relative_to(ROOT))})


def publish(value):
    state = json.loads(STATE.read_text()) if STATE.exists() else {'status': 'in_progress', 'wave': WAVE, 'targets': []}
    state['targets'] = [x for x in state['targets'] if x['target'] != value['target']] + [value]
    state['status'] = 'completed' if len(state['targets']) == len(PANEL) and all(x['validated'] for x in state['targets']) else 'in_progress'
    state['updated_at'] = datetime.now(timezone.utc).isoformat()
    temp = STATE.with_suffix('.tmp')
    save(temp, state)
    temp.replace(STATE)


def prepare(cfg):
    name = cfg['id']
    folder = ROOT / 'targets' / name
    if STATE.exists() and any(x['target'] == name and x.get('validated') for x in json.loads(STATE.read_text())['targets']):
        print(name, 'already published; frozen inputs unchanged', flush=True)
        return
    path = source(folder, cfg['pdb'])
    rs = canonical(chain(path, cfg['antigen']))
    target_check = construct_continuity(rs)
    target = normalized(rs, 'A')
    cognate = bool(cfg.get('binder'))
    if cognate:
        raw_binder = canonical(chain(path, cfg['binder']))
        seed_rs = trim_binder(raw_binder, cfg.get('fwr4_re'))
        if cfg.get('trim_n'):
            seed_rs = seed_rs[cfg['trim_n']:]
        if cfg.get('trim_c'):
            seed_rs = seed_rs[:len(seed_rs) - cfg['trim_c']]
        trimmed_off = seq(raw_binder)[len(seq(seed_rs)):]
        seed_kind = 'experimental_cognate_single_domain_complex'
        seed_reference = f'{cfg["pdb"]} auth chain {cfg["binder"]}'
        hotspots, contacts = choose_hotspots(rs, rs, raw_binder)
    else:
        partner = chain(path, cfg['receptor'])
        seedpath, seedchain = seed_source(cfg['seed'])
        seed_rs = canonical(chain(seedpath, seedchain))
        seed_path, trimmed_off = seedpath, None
        seed_kind = 'unrelated_scaffold_unknown_binding'
        seed_reference = f'{cfg["seed"]} ({seedpath.relative_to(ROOT)} auth chain {seedchain})'
        hotspots, contacts = choose_hotspots(rs, rs, partner)
    binder_check = continuity(seed_rs)
    binder = normalized(seed_rs, 'B')
    sequence = seq(seed_rs)
    antibody_partner = bool(cfg.get('partner_is_antibody', True))
    basis = cfg.get('hotspot_basis') or ('experimental_cognate_single_domain_complex' if cognate
                                         else ('experimental_antibody_complex' if antibody_partner
                                               else 'experimental_partner_interface_not_antibody_epitope'))
    spec = copy.deepcopy(json.loads((ROOT / 'targets/pdl1/target.json').read_text()))
    item = {'id': f'{name}-vhh-exploration', 'antigen_id': name, 'name': cfg['name'], 'pdb_id': cfg['pdb'],
            'sequence_file': f'targets/{name}/antigen.fasta', 'structure_file': f'targets/{name}/seed-complex.pdb',
            'chain_sequences': {'A': seq(rs)}, 'binder_chain': 'B', 'seed_binder_sequence': sequence,
            'hotspot_chain': 'A', 'hotspots': hotspots}
    spec['targets'] = [item]
    protocol = spec['measurement_protocol']
    msa = folder / 'target.a3m'
    mp = folder / 'msa-provenance.json'
    if not msa.exists() or not mp.exists():
        raise ValueError(f'{name}: waiting for frozen target MSA')
    if sha(msa) != json.loads(mp.read_text())['sha256']:
        raise ValueError('MSA checksum mismatch')
    scope = (f'{cfg["name"]}: experimental single-domain-binder complex, exploratory VHH design' if cognate
             else f'{cfg["name"]}: unrelated-scaffold VHH design against an antibody-derived surface patch' if antibody_partner
             else f'{cfg["name"]}: unrelated-scaffold VHH design against an experimentally observed protein interface')
    protocol.update(scope=scope, msa_mode='target', protocol_status='research_candidate_target_msa',
                    target_msa={'path': str(msa.relative_to(ROOT)), 'sha256': sha(msa)},
                    buckets=[next(n for n in (256, 384, 512, 640, 768, 1024) if n >= len(rs) + len(sequence))],
                    note='Frozen target-only UniRef MSA, no binder/paired MSA or templates. Existing 15 structural-screening rules, not a calibrated cross-target binding classifier.')
    spec['reward_version'] = f'germinal-af3-{name}-target-msa-screening-{DATE}'
    save(folder / 'target.json', spec)
    output = folder / 'numbering'
    if not output.exists():
        subprocess.run([sys.executable, str(ROOT / 'src/tools.py'), '--target', name, '--workspace', str(ROOT),
                        'number', '--sequence', sequence, '--output', str(output.relative_to(ROOT))],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    numbered = json.loads((output / 'numbering.json').read_text())
    if ''.join(aa for _, aa in numbered['raw']['numbering'] if aa != '-') != sequence:
        raise ValueError(f'{name}: saved numbering belongs to a different seed; regenerate numbering explicitly')
    item.update({k: numbered[k] for k in ('cdr_positions', 'cdr3_positions')})
    if cognate:
        pose = {'method': 'deposited experimental antigen/binder coordinates retained unchanged; no rigid transfer, no sequence optimization or AF3',
                'binding_evidence': True, 'reward_used': False,
                'trimmed_off_residues': trimmed_off}
    else:
        pose = place(target, binder, hotspots, item['cdr3_positions'])
    write_pdb(folder / 'target.pdb', target)
    write_pdb(folder / 'seed-complex.pdb', target, binder)
    (folder / 'antigen.fasta').write_text(f'>{name}|{cfg["pdb"]}|source_chain_{cfg["antigen"]}|observed_construct\n{seq(rs)}\n')
    distances = cdist(coords(list(target)), coords(list(binder)))
    atom_check = heavy_atom_completeness(target, binder)
    hotspot_source = (f'{cfg["pdb"]} antigen {cfg["antigen"]} / deposited single-domain binder chain {cfg["binder"]}; closest deposited interface residues'
                      if cognate else
                      f'{cfg["pdb"]} antigen {cfg["antigen"]} / deposited antibody chain {cfg["receptor"]}; closest matched-residue heavy-atom contacts (Fab/Fv, not a single-domain binder)'
                      if antibody_partner else
                      f'{cfg["pdb"]} antigen {cfg["antigen"]} / deposited non-antibody partner chain {cfg["receptor"]} ({cfg.get("partner_class", "other")}); closest matched-residue heavy-atom contacts of an experimentally observed protein interface, not an antibody epitope')
    provenance = {'antigen': name, 'source_pdb': cfg['pdb'], 'source_chain': cfg['antigen'],
                  'source_binder_chain': cfg['binder'] if cognate else None,
                  'source_interface_reference_chain': None if cognate else cfg['receptor'],
                  'source_model': 1, 'source_method': MMCIF2Dict(path).get('_exptl.method'),
                  'source_title': MMCIF2Dict(path).get('_struct.title'),
                  'residue_mapping': residue_map(path, cfg['antigen'], rs),
                  'binder_residue_mapping': residue_map(path if cognate else seed_path, cfg['binder'] if cognate else SEEDS[cfg['seed']][1], seed_rs),
                  'antigen_continuity': target_check, 'binder_continuity': binder_check,
                  'seed_kind': seed_kind,
                  'seed_scaffold': seed_reference,
                  'seed_cysteine_count': sequence.count('C'), 'binder_residues_trimmed_off': trimmed_off,
                  'seed_pose': pose,
                  'hotspot_source': hotspot_source,
                  'hotspot_basis': basis,
                  'hotspot_details': contacts,
                  'prepared_seed_is_known_binder': bool(cognate),
                  'structural_evidence': {'original_antigen_cognate_single_domain_complex': bool(cognate),
                                          'original_antigen_cognate_antibody_complex': bool(antibody_partner and not cognate),
                                          'original_antigen_experimental_interface_reference': True,
                                          'exact_prepared_pair_retains_experimental_pose': bool(cognate),
                                          'note': ('Chain A keeps the deposited experimental antigen coordinates and chain B is the deposited single-domain binder in its observed pose.' if cognate
                                                   else 'Chain A keeps the deposited experimental antigen coordinates, but the observed interface partner (not a single-domain VHH) is not used as chain B.' if antibody_partner
                                                   else 'Chain A keeps the deposited experimental antigen coordinates; the interface reference is a non-antibody experimental partner. Chain B is an unrelated scaffold whose binding is unknown.')},
                  'measurement_evidence': {'affinity_or_function_assay_performed': False,
                                           'experimental_positive_or_negative_label_assigned': False,
                                           'prepared_construct_binding_status': 'structurally_observed_pair' if cognate else 'unknown'},
                  'limitations': cfg['note'],
                  'heavy_atom_completeness': atom_check,
                  'prepared_cross_chain_geometry': {'minimum_heavy_atom_distance_angstrom': round(float(distances.min()), 4),
                                                    'atom_pairs_under_2_3_angstrom': int((distances < 2.3).sum()), 'is_scoring_gate': False},
                  'coordinate_transformation': 'Selected observed canonical residues, original model 1, heavy atoms/selected altloc; renumbered consecutively from 1; no internal gap filled or re-joined.' + ('' if cognate else ' See seed_pose for the explicit geometric placement.'),
                  'seed_sha256': sha(folder / 'seed-complex.pdb'), 'target_sha256': sha(folder / 'target.pdb'),
                  'sequence_sha256': sha(folder / 'antigen.fasta'), 'numbering_sha256': sha(output / 'numbering.json'),
                  'source_files': [{'path': str(p.relative_to(ROOT)), 'url': f'https://files.rcsb.org/download/{p.stem}.cif', 'sha256': sha(p)}
                                   for p in sorted((folder / 'sources').glob('*.cif'))]}
    item['input_provenance'] = provenance
    seed_sentence = ('The initial seed is the experimentally deposited antigen/binder pair; explore sequence, backbone and pose '
                     'without a fixed mutation count. ' if cognate else
                     'The initial seed is an unrelated single-domain scaffold placed geometrically on the patch and has no measured affinity '
                     'for this antigen; explore sequence, backbone and pose without a fixed mutation count. ')
    item['constraints'] = ('Fixed antigen A sequence and hotspot patch. Submit complete canonical A/B coordinates with a single IMGT-numberable VHH B. '
                           + seed_sentence + cfg['note'] + ' Do not optimize submitted coordinates against an AF3 output to game sc_rmsd.')
    save(folder / 'target.json', spec)
    save(folder / 'provenance.json', provenance)
    from biology.measure import validate_design
    from biology.predict import prediction_input
    from settings import load_context
    ctx = load_context(name, ROOT)
    validate_design({'sequence': sequence}, ctx['target'], folder / 'seed-complex.pdb')
    prediction_input(ROOT, protocol, item, {'sequence': sequence})
    inspection = folder / 'inspection'
    if not inspection.exists():
        subprocess.run([sys.executable, str(ROOT / 'src/tools.py'), '--target', name, '--workspace', str(ROOT), 'inspect',
                        '--structure', str((folder / 'seed-complex.pdb').relative_to(ROOT)),
                        '--output', str(inspection.relative_to(ROOT))], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    assert json.loads((inspection / 'result.json').read_text())['chain_sequences'] == {'A': seq(rs), 'B': sequence}
    (folder / 'README.md').write_text(f'# {cfg["name"]}\n\n{cfg["note"]}\n\nSeed kind: `{seed_kind}`. Antigen {len(rs)} aa / binder {len(sequence)} aa; {sequence.count("C")} binder cysteines. Hotspots are new A-chain positions {hotspots}, basis `{basis}`.' + ('' if cognate else ' The scaffold is unrelated to this antigen and its binding is unmeasured.') + ' No experimental binary outcome is assigned and no AF3/reward was run in preparation.\n')
    publish({'target': name, 'site': item['id'], 'validated': True, 'validated_at': datetime.now(timezone.utc).isoformat(),
             'checks': {'load_context': True, 'inspect': True, 'number_complete_IMGT_VHH': True, 'validate_design': True,
                        'prediction_input_MSA_hash_query': True,
                        'continuous_backbones': True if target_check['continuous'] else ('declared_internal_break' if target_check['internal_break_count'] == 1 else f"declared_internal_breaks_{target_check['internal_break_count']}")},
             'antigen_length': len(rs), 'binder_length': len(sequence), 'seed_kind': seed_kind,
             'seed_scaffold': seed_reference if not cognate else None, 'prepared_seed_is_known_binder': bool(cognate),
             'hotspot_basis': basis, 'partner_is_antibody': bool(antibody_partner),
             'reward_version': spec['reward_version'], 'target_json_sha256': sha(folder / 'target.json'),
             'seed_sha256': sha(folder / 'seed-complex.pdb'), 'msa_sha256': sha(msa),
             'measurement_evidence': provenance['measurement_evidence'],
             'prepared_cross_chain_geometry': provenance['prepared_cross_chain_geometry'],
             'missing_sidechain_heavy_atoms': {k: v['missing_heavy_atom_count'] for k, v in atom_check['chains'].items()}})
    print(name, 'validated and published', len(rs), len(sequence), flush=True)


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--msa' in args:
        freeze_msa()
    else:
        for cfg in PANEL:
            if not args or cfg['id'] in args:
                prepare(cfg)
