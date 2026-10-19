"""Prepare panel-expansion wave A (13 human antigens with experimental single-domain binders).

Run with assets/envs/biology/bin/python targets/_prep/prepare_exta.py [target ...].
Use --msa once to retrieve/freeze this wave's target-only UniRef batch (default: all).
Never predicts/scores. Published targets are immutable; incomplete inputs are not queue eligible.

Every antigen is a real experimental single-domain-antibody (VHH/dAb) complex whose binder
contacts the antigen in the deposited coordinates (verified heavy-atom contacts <4A). Chain A
keeps the deposited antigen coordinates (observed residues only; unobserved internal gaps are
kept as explicit physical breaks and never re-joined). Chain B is the experimental single-domain
binder in its deposited pose. This project performs no assay and assigns no new label.
"""
from pathlib import Path
import copy, hashlib, json, re, subprocess, sys, tarfile, time, urllib.request, urllib.parse
from datetime import datetime, timezone
import numpy as np
from prepare_panel import (ROOT, sha, save, chain, canonical, seq, normalized, write_pdb,
                           align_mapping, choose_hotspots, coords, cdist, MMCIF2Dict, AA)
from prepare_extension import continuity, residue_map
from prepare_panel50_soluble import heavy_atom_completeness

WAVE = 'a'
DATE = '20261015'
STATE = ROOT / 'targets/_validation/panel-exta-validation-20261015.json'
BATCH = ROOT / 'targets/_msa/msa-panel-exta-20261015.json'
ARCHIVE = ROOT / 'targets/_msa/msa-panel-exta-20261015.tar.gz'

PANEL = json.loads(r'''
[
 {
  "id": "tnf",
  "name": "Tumor necrosis factor",
  "pdb": "5M2M",
  "antigen": "A",
  "binder": "F",
  "ag_id": "5M2M_1",
  "bd_ent": "5M2M_2",
  "note": "150-residue observed construct of Tumor necrosis factor (UniProt P01375) from PDB 5M2M auth chain A; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The experimentally deposited single-domain binder (auth chain F, 127 aa, 132 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "il23r",
  "name": "Interleukin-23 receptor",
  "pdb": "9MFG",
  "antigen": "A",
  "binder": "G",
  "ag_id": "9MFG_1",
  "bd_ent": "9MFG_2",
  "note": "284-residue observed construct of Interleukin-23 receptor (UniProt Q5VWK5) from PDB 9MFG auth chain A; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The experimentally deposited single-domain binder (auth chain G, 120 aa, 175 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "clc",
  "name": "Galectin-10",
  "pdb": "9UBR",
  "antigen": "M",
  "binder": "G",
  "ag_id": "9UBR_3",
  "bd_ent": "9UBR_2",
  "note": "140-residue observed construct of Galectin-10 (UniProt Q05315) from PDB 9UBR auth chain M; continuous observed chain. The experimentally deposited single-domain binder (auth chain G, 118 aa, 73 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "rhob",
  "name": "Rho-related GTP-binding protein RhoB",
  "pdb": "6SGE",
  "antigen": "A",
  "binder": "D",
  "ag_id": "6SGE_1",
  "bd_ent": "6SGE_2",
  "note": "178-residue observed construct of Rho-related GTP-binding protein RhoB (UniProt P62745) from PDB 6SGE auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain D, 134 aa, 127 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "il12b",
  "name": "Interleukin-12 subunit beta",
  "pdb": "4GRW",
  "antigen": "B",
  "binder": "H",
  "ag_id": "4GRW_2",
  "bd_ent": "4GRW_5",
  "note": "293-residue observed construct of Interleukin-12 subunit beta (UniProt P29460) from PDB 4GRW auth chain B; 3 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The experimentally deposited single-domain binder (auth chain H, 123 aa, 115 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "gp6",
  "name": "Platelet glycoprotein VI",
  "pdb": "7NMU",
  "antigen": "AAA",
  "binder": "CCC",
  "ag_id": "7NMU_1",
  "bd_ent": "7NMU_2",
  "note": "174-residue observed construct of Platelet glycoprotein VI (UniProt Q9HCN6) from PDB 7NMU auth chain AAA; 1 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The experimentally deposited single-domain binder (auth chain CCC, 128 aa, 131 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "tmprss2",
  "name": "Transmembrane protease serine 2",
  "pdb": "9JD0",
  "antigen": "C",
  "binder": "E",
  "ag_id": "9JD0_2",
  "bd_ent": "9JD0_3",
  "note": "238-residue observed construct of Transmembrane protease serine 2 (UniProt O15393) from PDB 9JD0 auth chain C; continuous observed chain. The experimentally deposited single-domain binder (auth chain E, 122 aa, 129 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "itgam",
  "name": "Integrin alpha-M",
  "pdb": "9GMU",
  "antigen": "A",
  "binder": "D",
  "ag_id": "9GMU_1",
  "bd_ent": "9GMU_2",
  "note": "184-residue observed construct of Integrin alpha-M (UniProt P11215) from PDB 9GMU auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain D, 122 aa, 123 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "c1qb",
  "name": "Complement C1q subcomponent subunit B",
  "pdb": "6Z6V",
  "antigen": "B",
  "binder": "G",
  "ag_id": "6Z6V_2",
  "bd_ent": "6Z6V_4",
  "note": "133-residue observed construct of Complement C1q subcomponent subunit B (UniProt P02746) from PDB 6Z6V auth chain B; continuous observed chain. The experimentally deposited single-domain binder (auth chain G, 122 aa, 118 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "plau",
  "name": "Urokinase-type plasminogen activator",
  "pdb": "5HGG",
  "antigen": "B",
  "binder": "S",
  "ag_id": "5HGG_1",
  "bd_ent": "5HGG_2",
  "contacts": 84,
  "note": "246-residue observed construct of Urokinase-type plasminogen activator (UniProt P00749) from PDB 5HGG auth chain B; continuous observed chain, the catalytic serine-protease region observed in this entry. The experimentally deposited single-domain binder (auth chain S, 128 aa llama VHH Nb4; 84 heavy-atom contacts <4 A with the antigen, minimum heavy-atom distance 2.58 A) is retained in its deposited pose and defines the real contact hotspot patch. Chains A and T are a second copy of the same uPA/Nb4 pair in the asymmetric unit (79 contacts) and are not used; the cross pairs A-S and B-T have only 19 and 23 contacts. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "tcn2",
  "name": "Transcobalamin-2",
  "pdb": "7QBE",
  "antigen": "A",
  "binder": "E",
  "ag_id": "7QBE_1",
  "bd_ent": "7QBE_3",
  "note": "394-residue observed construct of Transcobalamin-2 (UniProt P20062) from PDB 7QBE auth chain A; 2 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The experimentally deposited single-domain binder (auth chain E, 123 aa, 120 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "tor1aip1",
  "name": "Torsin-1A-interacting protein 1",
  "pdb": "4TVS",
  "antigen": "A",
  "binder": "a",
  "ag_id": "4TVS_1",
  "bd_ent": "4TVS_2",
  "note": "224-residue observed construct of Torsin-1A-interacting protein 1 (UniProt Q5JTV8) from PDB 4TVS auth chain A; continuous observed chain. The experimentally deposited single-domain binder (auth chain a, 128 aa, 101 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 },
 {
  "id": "cdk7",
  "name": "Cyclin-dependent kinase 7",
  "pdb": "8PYR",
  "antigen": "A",
  "binder": "D",
  "ag_id": "8PYR_1",
  "bd_ent": "8PYR_4",
  "note": "264-residue observed construct of Cyclin-dependent kinase 7 (UniProt P50613) from PDB 8PYR auth chain A; 2 unobserved internal gap(s) kept as explicit physical break(s), never re-joined or filled. The experimentally deposited single-domain binder (auth chain D, 114 aa, 114 heavy-atom contacts <4 A with the antigen) is retained in its deposited pose and defines the real contact hotspot patch. This is an experimental complex in an isolated-construct context; the prepared pair is not a recreated affinity or functional measurement."
 }
]
''')


def trim_binder(seed_rs):
    """Drop expression tags/extra residues outside the single IMGT VHH domain boundary."""
    s = seq(seed_rs)
    ends = [m.end() for m in re.finditer(r'WG[QK]G[TQ]?[A-Z]VTVS[S]?', s)]
    end = ends[-1] if ends else len(s)
    start = 1 if (s[:1] == 'M' and re.match(r'[QEAD]VQL|QVQL|QLVE|QLQA|AVQL|VQLQ|LQLV', s[1:6])) else 0
    return seed_rs[start:end]


def source(folder, pdb):
    path = folder / 'sources' / f'{pdb}.cif'
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(f'https://files.rcsb.org/download/{pdb}.cif', timeout=120).read())
    return path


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
        digest = hashlib.sha256(text.encode()).hexdigest()
        record = {'endpoint': endpoint, 'service': 'ColabFold MMseqs2 public API', 'mode': 'all', 'paired': False,
                  'templates': False, 'query_length': len(sequence), 'rows': len(rows),
                  'unique_aligned_rows': len(set(rows)), 'sha256': digest, 'archive_sha256': sha(ARCHIVE),
                  'query_sha256': hashlib.sha256(sequence.encode()).hexdigest(), 'source_query': int(q),
                  'transformation': 'select matching NUL-delimited UniRef A3M record; preserve lowercase insertions',
                  'database_release': 'not exposed; alignment frozen by hash',
                  'retrieved_at': datetime.now(timezone.utc).isoformat(),
                  'archive_file': str(ARCHIVE.relative_to(ROOT)), 'batch_manifest': str(BATCH.relative_to(ROOT))}
        if msa.exists() and msa.read_text() != text:
            raise ValueError(f'{name}: frozen MSA differs')
        if msa.exists() and provenance.exists():
            saved = json.loads(provenance.read_text())
            if saved['sha256'] != digest:
                raise ValueError(f'{name}: frozen MSA content differs from the previously published A3M')
            if saved['archive_sha256'] == record['archive_sha256']:
                continue
            record['refresh_history'] = saved.get('refresh_history', []) + [{
                'reason': 'same-wave MSA batch re-frozen after a panel edit; the A3M content is byte-identical, only the batch container was re-downloaded under a new ticket',
                'previous_archive_file': saved.get('archive_file'), 'previous_archive_sha256': saved.get('archive_sha256'),
                'previous_endpoint': saved.get('endpoint'), 'previous_retrieved_at': saved.get('retrieved_at'),
                'refreshed_at': record['retrieved_at']}]
        else:
            msa.write_text(text)
        save(provenance, record)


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
    binding = chain(path, cfg['binder'])
    seed_rs = trim_binder(canonical(binding))
    target_check = construct_continuity(rs)
    binder_check = continuity(seed_rs)
    target = normalized(rs, 'A')
    binder = normalized(seed_rs, 'B')
    sequence = seq(seed_rs)
    hotspots, contacts = choose_hotspots(rs, rs, binding)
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
    protocol.update(scope=f'{cfg["name"]}: experimental single-domain-binder complex, exploratory VHH design',
                    msa_mode='target', protocol_status='research_candidate_target_msa',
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
    write_pdb(folder / 'target.pdb', target)
    write_pdb(folder / 'seed-complex.pdb', target, binder)
    (folder / 'antigen.fasta').write_text(f'>{name}|{cfg["pdb"]}|source_chain_{cfg["antigen"]}|observed_experimental_complex_construct\n{seq(rs)}\n')
    distances = cdist(coords(list(target)), coords(list(binder)))
    atom_check = heavy_atom_completeness(target, binder)
    provenance = {'antigen': name, 'source_pdb': cfg['pdb'], 'source_chain': cfg['antigen'], 'source_binder_chain': cfg['binder'],
                  'source_model': 1, 'source_method': MMCIF2Dict(path).get('_exptl.method'),
                  'source_title': MMCIF2Dict(path).get('_struct.title'),
                  'residue_mapping': residue_map(path, cfg['antigen'], rs),
                  'binder_residue_mapping': residue_map(path, cfg['binder'], seed_rs),
                  'antigen_continuity': target_check, 'binder_continuity': binder_check,
                  'seed_kind': 'experimental_cognate_single_domain_complex',
                  'seed_scaffold': f'{cfg["pdb"]} auth chain {cfg["binder"]}', 'seed_source_chain': cfg['binder'],
                  'seed_cysteine_count': sequence.count('C'),
                  'seed_pose': {'method': 'deposited experimental antigen/binder coordinates retained unchanged; no rigid transfer, no sequence optimization or AF3',
                                'binding_evidence': True, 'reward_used': False},
                  'hotspot_source': f'{cfg["pdb"]} antigen {cfg["antigen"]} / binder {cfg["binder"]}; closest deposited interface residues',
                  'hotspot_details': contacts,
                  'prepared_seed_is_known_binder': True,
                  'structural_evidence': {'original_antigen_cognate_single_domain_complex': True,
                                          'exact_prepared_pair_retains_experimentally_observed_coordinates': True,
                                          'note': 'A deposited complex is structural support, not a recreated affinity, functional or biological-success measurement.'},
                  'measurement_evidence': {'affinity_or_function_assay_performed': False,
                                           'experimental_positive_or_negative_label_assigned': False,
                                           'prepared_construct_binding_status': 'structurally_observed_pair'},
                  'limitations': cfg['note'],
                  'heavy_atom_completeness': atom_check,
                  'prepared_cross_chain_geometry': {'minimum_heavy_atom_distance_angstrom': round(float(distances.min()), 4),
                                                    'atom_pairs_under_2_3_angstrom': int((distances < 2.3).sum()), 'is_scoring_gate': False},
                  'coordinate_transformation': 'Selected observed canonical residues, original model 1, heavy atoms/selected altloc; renumbered consecutively from 1; no internal gap filled or re-joined.',
                  'seed_sha256': sha(folder / 'seed-complex.pdb'), 'target_sha256': sha(folder / 'target.pdb'),
                  'sequence_sha256': sha(folder / 'antigen.fasta'), 'numbering_sha256': sha(output / 'numbering.json'),
                  'source_files': [{'path': str(p.relative_to(ROOT)), 'url': f'https://files.rcsb.org/download/{p.stem}.cif', 'sha256': sha(p)}
                                   for p in sorted((folder / 'sources').glob('*.cif'))]}
    item['input_provenance'] = provenance
    item['constraints'] = ('Fixed antigen A sequence and hotspot patch. Submit complete canonical A/B coordinates with a single IMGT-numberable VHH B. '
                           'The initial seed is the experimentally deposited antigen/binder pair; explore sequence, backbone and pose without a fixed mutation count. '
                           + cfg['note'] + ' Do not optimize submitted coordinates against an AF3 output to game sc_rmsd.')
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
    (folder / 'README.md').write_text(f'# {cfg["name"]}\n\n{cfg["note"]}\n\nSeed kind: `experimental_cognate_single_domain_complex`. Antigen {len(rs)} aa / binder {len(sequence)} aa; {sequence.count("C")} binder cysteines. Hotspots are new A-chain positions {hotspots}.\n\nSource structure, exact residue maps and hashes are preserved in `sources/` and `provenance.json`. Actual `numbering/` and `inspection/` tool calls passed. A deposited complex is not a recreated affinity/functional measurement; no experimental binary outcome is assigned and no AF3/reward was run in preparation.\n')
    publish({'target': name, 'site': item['id'], 'validated': True, 'validated_at': datetime.now(timezone.utc).isoformat(),
             'checks': {'load_context': True, 'inspect': True, 'number_complete_IMGT_VHH': True, 'validate_design': True,
                        'prediction_input_MSA_hash_query': True,
                        'continuous_backbones': True if target_check['continuous'] else ('declared_internal_break' if target_check['internal_break_count'] == 1 else f"declared_internal_breaks_{target_check['internal_break_count']}")},
             'antigen_length': len(rs), 'binder_length': len(sequence), 'seed_kind': 'experimental_cognate_single_domain_complex',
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
