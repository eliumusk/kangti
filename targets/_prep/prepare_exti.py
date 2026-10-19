"""Prepare panel-expansion wave I (16 human antigens: 0 with a deposited experimental single-domain binder complex, 16 with an experimentally observed antibody/partner interface and an unrelated-scaffold seed).

Run with assets/envs/biology/bin/python targets/_prep/prepare_exti.py [target ...].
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
                           align_mapping, choose_hotspots, hotspot_alternatives, place, coords, cdist, MMCIF2Dict, AA)
from prepare_extension import continuity, residue_map
from prepare_panel50_soluble import heavy_atom_completeness

WAVE = 'i'
DATE = '20261016'
STATE = ROOT / 'targets/_validation/panel-exti-validation-20261016.json'
BATCH = ROOT / 'targets/_msa/msa-panel-exti-20261016.json'
ARCHIVE = ROOT / 'targets/_msa/msa-panel-exti-20261016.tar.gz'

SEEDS = {"7D12": ["targets/egfr/sources/4KRL.cif", "B"], "VHH2": ["targets/il1b/sources/5M2J.cif", "D"]}

PANEL = json.loads(r'''
[
 {
  "id": "btn2a1",
  "name": "Butyrophilin subfamily 2 member A1",
  "pdb": "9DPE",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "9DPE_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 96,
  "note": "214-residue observed construct of Butyrophilin subfamily 2 member A1 (UniProt Q7KYR7) from PDB 9DPE auth chain A; continuous observed chain. The deposited partner (auth chain H, 230 aa, Fab/Fv; 96 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "pthlh",
  "name": "Parathyroid hormone-related protein",
  "pdb": "3FFD",
  "antigen": "P",
  "receptor": "A",
  "ag_id": "3FFD_1",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 95,
  "note": "18-residue observed construct of Parathyroid hormone-related protein (UniProt P12272) from PDB 3FFD auth chain P; continuous observed chain. The deposited partner (auth chain A, 210 aa, Fab/Fv; 95 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed. Short observed construct (18 aa); the rest of the protein is not modelled in this entry."
 },
 {
  "id": "ncr1",
  "name": "Natural cytotoxicity triggering receptor 1",
  "pdb": "6IAP",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "6IAP_4",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 94,
  "note": "182-residue observed construct of Natural cytotoxicity triggering receptor 1 (UniProt O76036) from PDB 6IAP auth chain A; continuous observed chain. The deposited partner (auth chain H, 220 aa, Fab/Fv; 94 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "arg2",
  "name": "Arginase-2, mitochondrial",
  "pdb": "6SS2",
  "antigen": "AAA",
  "receptor": "HHH",
  "ag_id": "6SS2_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 94,
  "note": "319-residue observed construct of Arginase-2, mitochondrial (UniProt P78540) from PDB 6SS2 auth chain AAA; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain HHH, 222 aa, Fab/Fv; 94 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "asgr2",
  "name": "Asialoglycoprotein receptor 2",
  "pdb": "8URF",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "8URF_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 93,
  "note": "128-residue observed construct of Asialoglycoprotein receptor 2 (UniProt P07307) from PDB 8URF auth chain A; continuous observed chain. The deposited partner (auth chain H, 211 aa, Fab/Fv; 93 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "arrb1",
  "name": "Beta-arrestin-1",
  "pdb": "9ZZO",
  "antigen": "C",
  "receptor": "H",
  "ag_id": "9ZZO_4",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 92,
  "note": "351-residue observed construct of Beta-arrestin-1 (UniProt P49407) from PDB 9ZZO auth chain C; continuous observed chain. The deposited partner (auth chain H, 207 aa, Fab/Fv; 92 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "fcgrt",
  "name": "IgG receptor FcRn large subunit p51",
  "pdb": "6NHA",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "6NHA_4",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 90,
  "note": "256-residue observed construct of IgG receptor FcRn large subunit p51 (UniProt P55899) from PDB 6NHA auth chain A; 2 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 211 aa, Fab/Fv; 90 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "acvr2b",
  "name": "Activin receptor type-2B",
  "pdb": "7OLY",
  "antigen": "C",
  "receptor": "H",
  "ag_id": "7OLY_3",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 88,
  "note": "95-residue observed construct of Activin receptor type-2B (UniProt Q13705) from PDB 7OLY auth chain C; continuous observed chain. The deposited partner (auth chain H, 219 aa, Fab/Fv; 88 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "cd27",
  "name": "CD27 antigen",
  "pdb": "8DS5",
  "antigen": "A",
  "receptor": "C",
  "ag_id": "8DS5_3",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 88,
  "note": "96-residue observed construct of CD27 antigen (UniProt P26842) from PDB 8DS5 auth chain A; continuous observed chain. The deposited partner (auth chain C, 212 aa, Fab/Fv; 88 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "grem1",
  "name": "Gremlin-1",
  "pdb": "8B7H",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "8B7H_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 87,
  "note": "74-residue observed construct of Gremlin-1 (UniProt O60565) from PDB 8B7H auth chain A; 3 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 221 aa, Fab/Fv; 87 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "ereg",
  "name": "Proepiregulin",
  "pdb": "5E8D",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "5E8D_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 87,
  "note": "43-residue observed construct of Proepiregulin (UniProt O14944) from PDB 5E8D auth chain A; continuous observed chain. The deposited partner (auth chain H, 216 aa, Fab/Fv; 87 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed. Short observed construct (43 aa); the rest of the protein is not modelled in this entry."
 },
 {
  "id": "stub1",
  "name": "E3 ubiquitin-protein ligase CHIP",
  "pdb": "9O7G",
  "antigen": "B",
  "receptor": "C",
  "ag_id": "9O7G_1",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 85,
  "note": "72-residue observed construct of E3 ubiquitin-protein ligase CHIP (UniProt Q9UNE7) from PDB 9O7G auth chain B; continuous observed chain. The deposited partner (auth chain C, 121 aa, Fab/Fv; 85 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "cd33",
  "name": "Myeloid cell surface antigen CD33",
  "pdb": "9VL2",
  "antigen": "D",
  "receptor": "E",
  "ag_id": "9VL2_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 44,
  "note": "214-residue observed construct of Myeloid cell surface antigen CD33 (UniProt P20138) from PDB 9VL2 auth chain D; continuous observed chain. The deposited partner (auth chain E, 213 aa, Fab/Fv; 44 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "kdr",
  "name": "Vascular endothelial growth factor receptor 2",
  "pdb": "3S35",
  "antigen": "X",
  "receptor": "H",
  "ag_id": "3S35_1",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 84,
  "note": "112-residue observed construct of Vascular endothelial growth factor receptor 2 (UniProt P35968) from PDB 3S35 auth chain X; continuous observed chain. The deposited partner (auth chain H, 211 aa, Fab/Fv; 84 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 },
 {
  "id": "cdca8",
  "name": "Borealin",
  "pdb": "9D41",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "9D41_2",
  "seed": "7D12",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 83,
  "note": "55-residue observed construct of Borealin (UniProt Q53HL2) from PDB 9D41 auth chain A; continuous observed chain. The deposited partner (auth chain H, 224 aa, Fab/Fv; 83 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold 7D12 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed. Short observed construct (55 aa); the rest of the protein is not modelled in this entry."
 },
 {
  "id": "azgp1",
  "name": "Zinc-alpha-2-glycoprotein",
  "pdb": "13BR",
  "antigen": "A",
  "receptor": "H",
  "ag_id": "13BR_2",
  "seed": "VHH2",
  "kind": "unrelated_scaffold_unknown_binding",
  "partner_class": "fab",
  "contacts": 81,
  "note": "160-residue observed construct of Zinc-alpha-2-glycoprotein (UniProt P25311) from PDB 13BR auth chain A; 3 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The deposited partner (auth chain H, 121 aa, Fab/Fv; 81 heavy-atom contacts <4 A with the antigen) defines the real contact patch. That partner is not a single-domain VHH and is not used as chain B. The initial seed is the unrelated scaffold VHH2 placed geometrically on the patch; its binding to this antigen is unknown and is not claimed."
 }
]
''')


# A declared three-residue contact patch is only usable if a rigid unrelated scaffold docks on it without
# clashing AND still touches it; the closest three contacts are not always the dockable ones. Retry other
# equally real contact triples first with the original centred search, then with a wider in-plane search.
MAX_PATCH_ALTERNATIVES = 64
MAX_LATERAL_PATCH_ALTERNATIVES = 24
MIN_PATCH_CONTACTS = 10
LATERAL_PATCH_OFFSETS = ((0.0, 0.0), (6.0, 0.0), (-6.0, 0.0), (12.0, 0.0), (-12.0, 0.0))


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
    hotspot_selection = None
    if cognate:
        pose = {'method': 'deposited experimental antigen/binder coordinates retained unchanged; no rigid transfer, no sequence optimization or AF3',
                'binding_evidence': True, 'reward_used': False,
                'trimmed_off_residues': trimmed_off}
    else:
        primary_hotspots = list(hotspots)
        try:
            pose = place(target, binder, hotspots, item['cdr3_positions'])
        except ValueError as primary_error:
            pose = None
            tried = 0
            for stage, lateral_offsets in (('centred', None), ('lateral', LATERAL_PATCH_OFFSETS)):
                stage_tried = 0
                for alternative, alternative_details in hotspot_alternatives(rs, rs, partner, primary_hotspots):
                    if stage_tried >= (MAX_PATCH_ALTERNATIVES if lateral_offsets is None else MAX_LATERAL_PATCH_ALTERNATIVES):
                        break
                    stage_tried += 1
                    tried += 1
                    try:
                        candidate_pose = place(target, binder, alternative, item['cdr3_positions'],
                                               **({} if lateral_offsets is None else {'laterals': lateral_offsets}))
                    except ValueError:
                        continue
                    if candidate_pose['cdr3_hotspot_atom_pairs_under_5_3A'] < MIN_PATCH_CONTACTS:
                        continue
                    pose, contacts = candidate_pose, alternative_details
                    hotspot_selection = {
                        'primary_positions': primary_hotspots, 'primary_placement_error': str(primary_error),
                        'selected_positions': alternative, 'alternative_triples_tried': tried,
                        'placed_with': stage, 'minimum_declared_patch_contacts_under_5_3A': MIN_PATCH_CONTACTS,
                        'reason': ('the three closest matched interface contacts admitted no clash-free rigid scaffold '
                                   'placement, so an equally real contact triple from the same experimental interface '
                                   'that the scaffold still touches was declared instead; the interface evidence is '
                                   'unchanged')}
                    hotspots = alternative
                    item['hotspots'] = hotspots
                    break
                if pose is not None:
                    break
            if pose is None:
                raise ValueError(f'{name}: no clash-free rigid scaffold placement that also contacts its declared '
                                 f'patch (primary {primary_hotspots}: {primary_error}); {tried} alternative contact '
                                 f'triples from the same experimental interface were also tried') from primary_error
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
                  'hotspot_selection': hotspot_selection,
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
    (folder / 'README.md').write_text(f'# {cfg["name"]}\n\n{cfg["note"]}\n\nSeed kind: `{seed_kind}`. Antigen {len(rs)} aa / binder {len(sequence)} aa; {sequence.count("C")} binder cysteines. Hotspots are new A-chain positions {hotspots}, basis `{basis}`.' + ('' if not hotspot_selection else ' The declared patch was reselected from the same experimental interface because the closest-three-contacts triplet admitted no clash-free scaffold placement, so an equally real more compact contact triple was declared; see hotspot_selection in provenance.json.') + ('' if cognate else ' The scaffold is unrelated to this antigen and its binding is unmeasured.') + ' No experimental binary outcome is assigned and no AF3/reward was run in preparation.\n')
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
