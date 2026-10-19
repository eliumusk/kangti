"""Prepare panel-expansion wave D (16 human antigens: 2 with a deposited experimental single-domain binder complex, 14 with an experimentally observed antibody/partner interface and an unrelated-scaffold seed).

Run with assets/envs/biology/bin/python targets/_prep/prepare_extd.py [target ...].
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

WAVE = 'd'
DATE = '20261016'
STATE = ROOT / 'targets/_validation/panel-extd-validation-20261016.json'
BATCH = ROOT / 'targets/_msa/msa-panel-extd-20261016.json'
ARCHIVE = ROOT / 'targets/_msa/msa-panel-extd-20261016.tar.gz'

SEEDS = {"7D12": ["targets/egfr/sources/4KRL.cif", "B"], "VHH2": ["targets/il1b/sources/5M2J.cif", "D"]}

PANEL = json.loads(r'''
[
 {
  "id": "mica",
  "name": "MHC class I chain-related protein A",
  "pdb": "7S7I",
  "antigen": "D",
  "receptor": "U",
  "ag_id": "7S7I_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 103,
  "note": "93-residue observed construct of MHC class I chain-related protein A (UniProt H9CTV0) from PDB 7S7I auth chain D; continuous observed chain. The deposited partner (auth chain U, 212 aa, Fab/Fv; 103 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "ifna2",
  "name": "Interferon alpha-2",
  "pdb": "4Z5R",
  "antigen": "X",
  "receptor": "Y",
  "ag_id": "4Z5R_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 69,
  "note": "137-residue observed construct of Interferon alpha-2 (UniProt P01563) from PDB 4Z5R auth chain X; 2 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain Y, 110 aa, Fab/Fv; 69 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "bmpr1a",
  "name": "Bone morphogenetic protein receptor type-1A",
  "pdb": "3NH7",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "3NH7_1",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 130,
  "note": "85-residue observed construct of Bone morphogenetic protein receptor type-1A (UniProt P36894) from PDB 3NH7 auth chain A; continuous observed chain. The deposited partner (auth chain H, 207 aa, Fab/Fv; 130 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "tpsab1",
  "name": "Tryptase alpha/beta-1",
  "pdb": "6VVU",
  "antigen": "D",
  "receptor": "G",
  "ag_id": "6VVU_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 103,
  "note": "242-residue observed construct of Tryptase alpha/beta-1 (UniProt Q15661) from PDB 6VVU auth chain D; continuous observed chain. The deposited partner (auth chain G, 217 aa, Fab/Fv; 103 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "nectin4",
  "name": "Nectin-4",
  "pdb": "9UCL",
  "antigen": "H",
  "receptor": "E",
  "ag_id": "9UCL_3",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "nanobody",
  "contacts": 144,
  "note": "116-residue observed construct of Nectin-4 (UniProt Q96NY8) from PDB 9UCL auth chain H; continuous observed chain. The deposited partner (auth chain E, 242 aa) is a 'Trimbody': the single-domain nanobody N4 fused C-terminally to a 117-residue trimerisation tail. Only the nanobody domain (auth residues 3-127 = 125 aa, the longest prefix that ANARCII numbers completely as a single IMGT heavy domain, ending at its framework-4 ...WGQGTLVAVVK) is kept as chain B in its deposited pose; the trimerisation tail is trimmed off and never used. 144 heavy-atom contacts <4 A with the antigen, all from the kept nanobody domain. Chains D/E/F are copies of the same entity, so one copy (E) on the same assembly as antigen chain H is used. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.",
  "binder": "E",
  "bd_ent": "9UCL_2",
  "trim_c": 117
 },
 {
  "id": "st14",
  "name": "Suppressor of tumorigenicity 14 protein",
  "pdb": "3BN9",
  "antigen": "A",
  "receptor": "F",
  "ag_id": "3BN9_3",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 194,
  "note": "241-residue observed construct of Suppressor of tumorigenicity 14 protein (UniProt Q9Y5Y6) from PDB 3BN9 auth chain A; continuous observed chain. The deposited partner (auth chain F, 224 aa, Fab/Fv; 194 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "crp",
  "name": "C-reactive protein",
  "pdb": "9JO7",
  "antigen": "B",
  "receptor": "C",
  "ag_id": "9JO7_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 70,
  "note": "206-residue observed construct of C-reactive protein (UniProt P02741) from PDB 9JO7 auth chain B; continuous observed chain. The deposited partner (auth chain C, 115 aa, CRP-specific heavy-chain-only antibody HCAb4, i.e. a single-domain VHH-like binder; 70 heavy-atom contacts <4 A with the antigen and 14 contacting antigen residues) is a single-domain antibody and is retained as chain B in its deposited pose. Chains C, E, G, I and J are copies of the same entity in this pentameric assembly; only the copy contacting antigen chain B (C) is used, and the neighbouring copies are not. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement.",
  "binder": "C",
  "bd_ent": "9JO7_2"
 },
 {
  "id": "htra1",
  "name": "Serine protease HTRA1",
  "pdb": "7SJN",
  "antigen": "B",
  "receptor": "D",
  "ag_id": "7SJN_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 134,
  "note": "194-residue observed construct of Serine protease HTRA1 (UniProt Q92743) from PDB 7SJN auth chain B; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain D, 117 aa, Fab/Fv; 134 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "il2ra",
  "name": "Interleukin-2 receptor subunit alpha",
  "pdb": "3IU3",
  "antigen": "J",
  "receptor": "C",
  "ag_id": "3IU3_1",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 106,
  "note": "116-residue observed construct of Interleukin-2 receptor subunit alpha (UniProt P01589) from PDB 3IU3 auth chain J; 2 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain C, 215 aa, Fab/Fv; 106 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "klrk1",
  "name": "NKG2-D type II integral membrane protein",
  "pdb": "9DH2",
  "antigen": "S",
  "receptor": "Q",
  "ag_id": "9DH2_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 79,
  "note": "123-residue observed construct of NKG2-D type II integral membrane protein (UniProt P26718) from PDB 9DH2 auth chain S; continuous observed chain. The deposited partner (auth chain Q, 211 aa, Fab/Fv; 79 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "ngf",
  "name": "Beta-nerve growth factor",
  "pdb": "4EDX",
  "antigen": "V",
  "receptor": "H",
  "ag_id": "4EDX_3",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 84,
  "note": "101-residue observed construct of Beta-nerve growth factor (UniProt P01138) from PDB 4EDX auth chain V; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 216 aa, Fab/Fv; 84 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "erbb3",
  "name": "Receptor tyrosine-protein kinase erbB-3",
  "pdb": "7D85",
  "antigen": "D",
  "receptor": "F",
  "ag_id": "7D85_3",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 96,
  "note": "193-residue observed construct of Receptor tyrosine-protein kinase erbB-3 (UniProt P21860) from PDB 7D85 auth chain D; continuous observed chain. The deposited partner (auth chain F, 213 aa, Fab/Fv; 96 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "tapbp",
  "name": "Tapasin",
  "pdb": "7TUF",
  "antigen": "D",
  "receptor": "H",
  "ag_id": "7TUF_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 103,
  "note": "343-residue observed construct of Tapasin (UniProt O15533) from PDB 7TUF auth chain D; 5 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 221 aa, Fab/Fv; 103 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "fgfr2",
  "name": "Fibroblast growth factor receptor 2",
  "pdb": "4WV1",
  "antigen": "C",
  "receptor": "B",
  "ag_id": "4WV1_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 129,
  "note": "98-residue observed construct of Fibroblast growth factor receptor 2 (UniProt P21802) from PDB 4WV1 auth chain C; continuous observed chain. The deposited partner (auth chain B, 224 aa, Fab/Fv; 129 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "il9",
  "name": "Interleukin-9",
  "pdb": "7OX1",
  "antigen": "Y",
  "receptor": "F",
  "ag_id": "7OX1_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 68,
  "note": "105-residue observed construct of Interleukin-9 (UniProt P15248) from PDB 7OX1 auth chain Y; 3 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain F, 195 aa, Fab/Fv; 68 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "hla-dqb1",
  "name": "MHC class II HLA-DQ-beta-1",
  "pdb": "8W83",
  "antigen": "D",
  "receptor": "A",
  "ag_id": "8W83_1",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 65,
  "note": "181-residue observed construct of MHC class II HLA-DQ-beta-1 (UniProt O19712) from PDB 8W83 auth chain D; 3 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain A, 219 aa, Fab/Fv; 65 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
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
