"""Prepare the 3 BoltzGen-paper experimentally validated antigen inputs (PMVK, RFK, IDI2).

Run with assets/envs/biology/bin/python targets/prepare_boltzgen_paper.py [target ...].
Use --msa once to retrieve/freeze the target-only UniRef batch. Never predicts/scores.
Published targets are immutable; incomplete inputs are not queue eligible.

Seed complexes are NOT experimental complex structures: chain A keeps the deposited
crystal coordinates (3CH4/1NB0/2PNY input files byte-identical to RCSB downloads);
chain B is the BoltzGen-designed nanobody rigidly transferred from the BoltzGen-predicted
complex onto the crystal antigen frame. Binding evidence is external Adaptyv SPR
(plus one Sino Biological follow-up) from the BoltzGen paper data release; this project
performs no assay and assigns no new experimental label.
"""
from pathlib import Path
import copy, hashlib, json, subprocess, sys, tarfile, time, urllib.request, urllib.parse
from datetime import datetime, timezone
import numpy as np
from Bio.PDB import Superimposer
from prepare_panel import (ROOT, sha, save, chain, canonical, seq, normalized, write_pdb,
                           align_mapping, choose_hotspots, coords, cdist, MMCIF2Dict, AA)
from prepare_extension import continuity, residue_map
from prepare_panel50_soluble import heavy_atom_completeness

STAGING = ROOT / 'tasks/boltzgen-paper-targets'
STATE = ROOT / 'targets/boltzgen-paper-validation-20261012.json'
BATCH = ROOT / 'targets/msa-boltzgen-paper-20261012.json'
ARCHIVE = ROOT / 'targets/msa-boltzgen-paper-20261012.tar.gz'
BOLTZGEN_REPO = 'https://github.com/HannesStark/boltzgen'
BOLTZGEN_COMMIT = 'a07fea1153111ef453aaea7a15697ee05de9291f'
ADAPTYV_DATASET = 'boltzgen/adaptyv_data1'
ADAPTYV_REVISION = '912e8f1449134d9834ad490789ee1b473249311a'
SENSOGRAM_DATASET = 'boltzgen/update_sensograms'
SENSOGRAM_REVISION = 'b48523ab483f5152e14c67a568db247921eafd88'

PANEL = [
    dict(id='pmvk', name='Human phosphomevalonate kinase / BoltzGen 3ch4nano_17324',
         pdb='3CH4', staged_input='inputs/3ch4.cif', input_md5='25f5e967860978e71e5707ebef5087e1',
         parsed_chain='B', label_chain='A',
         design='3ch4nano_17324',
         complex_cif='designs/3ch4_PMVK_complex_cifs/qualityrank00001_3ch4nano_17324.cif',
         hit_fasta='designs/3ch4_PMVK_nano_hits.fasta', campaign_yaml='inputs/3ch4nano.yaml',
         summary_csv='adaptyv_data/summaries/PMVK_Binders_summary.csv',
         internal_break=dict(after_label=62, resume_label=70),
         measurements=[
             dict(replicate=1, kd_m=6.48040725343223e-9, kon=3193.85055464096, koff=0.0000206974523006739),
             dict(replicate=2, kd_m=5.79044054044708e-9, kon=2085.76844414838, koff=0.000012077518156982)],
         best_kd_nm=5.79, strength='strong', confidence='high', sino_confirmed=False,
         note='188-aa observed human phosphomevalonate kinase construct from 3CH4 (label chain A, auth chain B; label residues 1-62 and 70-195; flexible loop 63-69 unobserved in the crystal and in the BoltzGen predicted complex, retained as one explicit internal break and never re-joined). Sulfate/MPD crystallization additives omitted; no catalytic/metal context. Seed binder 3ch4nano_17324 is a BoltzGen-designed VHH measured by Adaptyv SPR at kd 6.48/5.79 nM (2 replicates, strong/high-confidence; not in the Sino follow-up confirmed set). The assay used the campaign target protein, not this exact crystal construct. The seed pose is the BoltzGen-predicted complex rigidly transferred onto the crystal antigen; it is NOT an experimental complex structure.'),
    dict(id='rfk', name='Human riboflavin kinase / BoltzGen 1nb0nano_41939',
         pdb='1NB0', staged_input='inputs/1nb0.cif', input_md5='46ae08b805b1b688b668c4bd6f34bbf7',
         parsed_chain='A', label_chain='A',
         design='1nb0nano_41939',
         complex_cif='designs/1nb0_RFK_complex_cifs/qualityrank00001_1nb0nano_41939.cif',
         hit_fasta='designs/1nb0_RFK_nano_hits.fasta', campaign_yaml='inputs/1nb0nano.yaml',
         summary_csv='adaptyv_data/summaries/RFK_Binders_summary.csv',
         measurements=[
             dict(replicate=1, kd_m=8.64760789962901e-9, kon=2273.5156055249, koff=0.0000196604715102669),
             dict(replicate=2, kd_m=9.0140803349498e-9, kon=2221.33974193954, koff=0.0000200233348850596)],
         best_kd_nm=8.65, strength='strong', confidence='low', sino_confirmed=False,
         note='147-aa observed human riboflavin kinase construct from 1NB0 chain A (label residues 1-147, continuous). Mg/ADP ligands omitted; kinase active-site and flavin-substrate context not represented. Seed binder 1nb0nano_41939 is a BoltzGen-designed VHH measured by Adaptyv SPR at kd 8.65/9.01 nM (2 replicates, strong/low-confidence; not in the Sino follow-up confirmed set). The assay used the campaign target protein, not this exact crystal construct. The seed pose is the BoltzGen-predicted complex rigidly transferred onto the crystal antigen; it is NOT an experimental complex structure.'),
    dict(id='idi2', name='Human isopentenyl-diphosphate delta-isomerase 2 / BoltzGen 2pnynano_38813',
         pdb='2PNY', staged_input='inputs/2pny.cif', input_md5='210e80b9714b0f8ae1b3ed83ce3c9935',
         parsed_chain='A', label_chain='A',
         design='2pnynano_38813',
         complex_cif='designs/2pny_IDI2_complex_cifs/qualityrank00004_2pnynano_38813.cif',
         hit_fasta='designs/2pny_IDI2_nano_hits.fasta', campaign_yaml='inputs/2pnynano.yaml',
         summary_csv='adaptyv_data/summaries/IDI2_binders_summary.csv',
         measurements=[
             dict(replicate=1, kd_m=5.24111507569394e-7, kon=30240.4197828308, koff=0.0158493520019108)],
         best_kd_nm=524.11, strength='medium', confidence='low', sino_confirmed=True,
         note='233-aa observed human isopentenyl-diphosphate delta-isomerase 2 construct from 2PNY chain A (label residues 14-246; the N-terminal His-tag label residues 1-13 are unobserved and omitted as an explicitly shortened construct). Ca/Mn/pyrophosphate/glycerol omitted; active-site context not represented. Seed binder 2pnynano_38813 is a BoltzGen-designed VHH measured by Adaptyv SPR at kd 524.11 nM (1 replicate, medium/low-confidence) and confirmed in the Sino Biological follow-up (Y). The assay used the campaign target protein, not this exact crystal construct. The seed pose is the BoltzGen-predicted complex rigidly transferred onto the crystal antigen; it is NOT an experimental complex structure.'),
]


def stage(folder, cfg):
    """Copy staged sources into the frozen target sources/; verify pinned checksums."""
    out = folder / 'sources'
    out.mkdir(parents=True, exist_ok=True)
    staged = []
    crystal = out / f"{cfg['pdb']}.cif"
    if not crystal.exists():
        crystal.write_bytes((STAGING / cfg['staged_input']).read_bytes())
    if hashlib.md5(crystal.read_bytes()).hexdigest() != cfg['input_md5']:
        raise ValueError(f"{cfg['id']}: staged crystal input md5 mismatch")
    staged.append(crystal)
    complex_path = out / Path(cfg['complex_cif']).name
    if not complex_path.exists():
        complex_path.write_bytes((STAGING / cfg['complex_cif']).read_bytes())
    staged.append(complex_path)
    yaml_path = out / Path(cfg['campaign_yaml']).name
    if not yaml_path.exists():
        yaml_path.write_bytes((STAGING / cfg['campaign_yaml']).read_bytes())
    staged.append(yaml_path)
    return crystal, complex_path, yaml_path, staged


def construct_continuity(rs, declared_break=None):
    """Standard continuity report; an internal break must be declared and is kept, never re-joined."""
    if any(not all(a in r for a in ('N', 'CA', 'C', 'O')) for r in rs):
        raise ValueError('Incomplete backbone')
    ids = [r.id[1] for r in rs]
    jumps = [(a, b) for a, b in zip(ids, ids[1:]) if b != a + 1]
    distances = [float(np.linalg.norm(a['C'].coord - b['N'].coord)) for a, b in zip(rs, rs[1:])]
    if not jumps:
        if not all(.9 < d < 1.8 for d in distances):
            raise ValueError('Peptide connectivity failure')
        report = continuity(rs)
        report['continuous'] = True
        return report
    if not declared_break or len(jumps) != 1 or list(jumps[0]) != [declared_break['after_label'], declared_break['resume_label']]:
        raise ValueError(f'Undeclared internal gap {jumps}; declare it explicitly or stop')
    i = ids.index(jumps[0][0])
    return {'continuous': False, 'residues': len(rs),
            'internal_missing_residues': jumps[0][1] - jumps[0][0] - 1,
            'breaks': [{'after_new_position': i + 1, 'source_label_seq_ids': list(jumps[0]),
                        'C_N_distance_angstrom': round(distances[i], 4)}],
            'min_adjacent_C_N_angstrom': round(min(distances), 4),
            'max_adjacent_C_N_angstrom': round(max(distances), 4),
            'note': 'Unobserved internal loop retained as an explicit physical break in one chain; segments are not re-joined and no coordinates are invented. Same construct and gap as the BoltzGen campaign input and its predicted complex.'}


def publish(value):
    state = json.loads(STATE.read_text()) if STATE.exists() else {'status': 'in_progress', 'targets': []}
    state['targets'] = [x for x in state['targets'] if x['target'] != value['target']] + [value]
    state['status'] = 'completed' if len(state['targets']) == len(PANEL) and all(x['validated'] for x in state['targets']) else 'in_progress'
    state['updated_at'] = datetime.now(timezone.utc).isoformat()
    temporary = STATE.with_suffix('.tmp')
    save(temporary, state)
    temporary.replace(STATE)


def freeze_msa():
    def staged_sequence(cfg):
        path = STAGING / cfg['staged_input']
        return seq(canonical(chain(path, cfg['parsed_chain'])))
    query = {str(101 + i): [c['id'], staged_sequence(c)] for i, c in enumerate(PANEL)}
    state = json.loads(BATCH.read_text()) if BATCH.exists() else {'service': 'ColabFold public MMseqs2 API', 'mode': 'all', 'database_release': 'not exposed; raw archive frozen', 'queries': query, 'polls': []}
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
    with tarfile.open(ARCHIVE, 'r:gz') as archive:
        member = next(x for x in archive.getmembers() if x.name.endswith('uniref.a3m'))
        records = archive.extractfile(member).read().decode().split('\x00')
    for q, (name, sequence) in query.items():
        hits = [r.strip() + '\n' for r in records if r.strip() and r.strip().splitlines()[0].split()[0] == '>' + q]
        if len(hits) != 1:
            raise ValueError(f'{name}: missing/ambiguous UniRef query record')
        text = hits[0]
        lines = text.splitlines()
        rows = []
        for line in lines:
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
        save(provenance, {'endpoint': endpoint, 'service': 'ColabFold MMseqs2 public API', 'mode': 'all', 'paired': False, 'templates': False, 'query_length': len(sequence), 'rows': len(rows), 'unique_aligned_rows': len(set(rows)), 'sha256': sha(msa), 'archive_sha256': sha(ARCHIVE), 'query_sha256': hashlib.sha256(sequence.encode()).hexdigest(), 'source_query': int(q), 'transformation': 'select matching NUL-delimited UniRef A3M record; preserve lowercase insertions', 'database_release': 'not exposed; alignment frozen by hash', 'retrieved_at': datetime.now(timezone.utc).isoformat(), 'archive_file': str(ARCHIVE.relative_to(ROOT)), 'batch_manifest': str(BATCH.relative_to(ROOT))})


def prepare(cfg):
    cfg = dict(cfg)
    name = cfg['id']
    folder = ROOT / 'targets' / name
    if STATE.exists() and any(x['target'] == name and x.get('validated') for x in json.loads(STATE.read_text())['targets']):
        print(name, 'already published; frozen inputs unchanged', flush=True)
        return
    path, complex_path, yaml_path, staged = stage(folder, cfg)
    source_rs = canonical(chain(path, cfg['parsed_chain']))
    rs = source_rs
    target_check = construct_continuity(rs, cfg.get('internal_break'))
    target = normalized(rs, 'A')
    # BoltzGen-predicted complex: chain A antigen (same sequence), chain B designed binder.
    ref_rs = canonical(chain(complex_path, 'A'))
    partner = chain(complex_path, 'B')
    seed_rs = canonical(partner)
    if seq(ref_rs) != seq(rs):
        raise ValueError(f'{name}: predicted-complex antigen sequence differs from crystal construct')
    hotspots, contacts = choose_hotspots(rs, ref_rs, partner)
    binder_check = continuity(seed_rs)
    binder = normalized(seed_rs, 'B')
    sequence = seq(seed_rs)
    hit_fasta = STAGING / cfg['hit_fasta']
    lines = hit_fasta.read_text().splitlines()
    fasta_records = {lines[i].split('|')[0].strip()[1:]: lines[i + 1].strip() for i in range(len(lines)) if lines[i].startswith('>')}
    if fasta_records.get(cfg['design']) != sequence:
        raise ValueError(f'{name}: complex binder sequence differs from the validated-hit FASTA')
    # Rigid C-alpha transfer of the predicted binder pose onto the crystal antigen frame.
    mapped = align_mapping(rs, ref_rs)
    pairs = [(i, j) for j, i in mapped.items() if rs[i].resname == ref_rs[j].resname]
    sup = Superimposer()
    sup.set_atoms([rs[i]['CA'] for i, j in pairs], [ref_rs[j]['CA'] for i, j in pairs])
    sup.apply(list(binder.get_atoms()))
    pose = {'method': 'rigid C-alpha least-squares transfer of the BoltzGen-predicted binder pose onto the experimental crystal antigen; no missing residues filled',
            'matched_C_alpha_count': len(pairs), 'alignment_rmsd_angstrom': round(sup.rms, 5),
            'rotation': sup.rotran[0].tolist(), 'translation': sup.rotran[1].tolist(),
            'source_antigen': f'BoltzGen predicted complex {complex_path.name} chain A',
            'destination_antigen': f'{cfg["pdb"]} label chain {cfg["label_chain"]}',
            'structure_evidence_for_parent_pair': False,
            'parent_pair_is': 'BoltzGen-predicted complex of an experimentally measured binder (Adaptyv SPR); not an experimental structure',
            'exact_prepared_complex_experimentally_observed': False,
            'exact_prepared_construct_binding': 'binder binding measured on the campaign target protein (external assay); this exact crystal-construct pair not re-assayed'}
    atom_check = heavy_atom_completeness(target, binder)
    if not atom_check['all_required_heavy_atoms_present']:
        counts = {k: v['missing_heavy_atom_count'] for k, v in atom_check['chains'].items()}
        cfg['note'] += f' Source/predicted coordinates have missing canonical heavy atoms {counts}; see provenance for exact atoms. Explicitly reconstruct and independently check missing atoms before using this seed as a full-atom design/reference for scoring; preserve the seed unchanged and record the repair.'
    spec = copy.deepcopy(json.loads((ROOT / 'targets/pdl1/target.json').read_text()))
    item = {'id': f'{name}-vhh-exploration', 'antigen_id': name, 'name': cfg['name'], 'pdb_id': cfg['pdb'], 'sequence_file': f'targets/{name}/antigen.fasta', 'structure_file': f'targets/{name}/seed-complex.pdb', 'chain_sequences': {'A': seq(rs)}, 'binder_chain': 'B', 'seed_binder_sequence': sequence, 'hotspot_chain': 'A', 'hotspots': hotspots}
    spec['targets'] = [item]
    protocol = spec['measurement_protocol']
    msa = folder / 'target.a3m'
    mp = folder / 'msa-provenance.json'
    if not msa.exists() or not mp.exists():
        raise ValueError(f'{name}: waiting for frozen target MSA')
    if sha(msa) != json.loads(mp.read_text())['sha256']:
        raise ValueError('MSA checksum mismatch')
    protocol.update(scope=cfg['name'], msa_mode='target', protocol_status='research_candidate_target_msa', target_msa={'path': str(msa.relative_to(ROOT)), 'sha256': sha(msa)}, buckets=[next(n for n in (256, 384, 512, 640, 768, 1024) if n >= len(rs) + len(sequence))], note='Frozen target-only UniRef MSA; no binder/paired MSA or templates. Existing 15 structural-screening rules, not a calibrated cross-target binding classifier. Structural source evidence and experimental measurement evidence are recorded separately.')
    spec['reward_version'] = f'germinal-af3-{name}-target-msa-screening-20261012'
    save(folder / 'target.json', spec)
    output = folder / 'numbering'
    if not output.exists():
        subprocess.run([sys.executable, str(ROOT / 'src/tools.py'), '--target', name, '--workspace', str(ROOT), 'number', '--sequence', sequence, '--output', str(output.relative_to(ROOT))], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    numbered = json.loads((output / 'numbering.json').read_text())
    sys.path.insert(0, str(ROOT / 'src'))
    from biology.numbering import mapping as imgt_mapping
    annotation = imgt_mapping(sequence, numbered['raw'])
    item.update({k: annotation[k] for k in ('cdr_positions', 'cdr3_positions')})
    write_pdb(folder / 'target.pdb', target)
    write_pdb(folder / 'seed-complex.pdb', target, binder)
    gap_tag = '' if target_check['continuous'] else '_internal_break_%d_%d' % (cfg['internal_break']['after_label'], cfg['internal_break']['resume_label'])
    (folder / 'antigen.fasta').write_text(f'>{name}|{cfg["pdb"]}|label_chain_{cfg["label_chain"]}|observed_construct{gap_tag}\n{seq(rs)}\n')
    local_sources = []
    urls = {path: [f'https://raw.githubusercontent.com/HannesStark/boltzgen/{BOLTZGEN_COMMIT}/example/hard_targets/{cfg["staged_input"].split("/")[-1]}', f'https://files.rcsb.org/download/{cfg["pdb"]}.cif'],
            complex_path: [f'https://huggingface.co/datasets/{ADAPTYV_DATASET}/resolve/{ADAPTYV_REVISION}/adaptyv_data.zip (member: generated_structures/{cfg["pdb"].lower()}/{complex_path.name})'],
            yaml_path: [f'https://raw.githubusercontent.com/HannesStark/boltzgen/{BOLTZGEN_COMMIT}/example/hard_targets/{Path(cfg["campaign_yaml"]).name}']}
    for p in staged:
        entry = {'path': str(p.relative_to(ROOT)), 'url': urls[p][0], 'sha256': sha(p)}
        if len(urls[p]) > 1:
            entry['also_available'] = urls[p][1:]
        local_sources.append(entry)
    if path in urls:
        local_sources[0]['rcsb_identity'] = 'byte-identical to https://files.rcsb.org/download/%s.cif (md5 %s), verified 2026-10-12' % (cfg['pdb'], cfg['input_md5'])
    structure = MMCIF2Dict(path)
    distances = cdist(coords(list(target)), coords(list(binder)))
    provenance = {'antigen': name, 'source_pdb': cfg['pdb'], 'source_chain': cfg['parsed_chain'], 'source_label_chain': cfg['label_chain'], 'source_model': 1, 'source_method': structure.get('_exptl.method'), 'source_title': structure.get('_struct.title'), 'residue_mapping': residue_map(path, cfg['parsed_chain'], rs), 'binder_residue_mapping': residue_map(complex_path, 'B', seed_rs), 'antigen_continuity': target_check, 'binder_continuity': binder_check,
                  'seed_kind': 'predicted_complex_measured_binder',
                  'seed_scaffold': cfg['design'], 'seed_scaffold_source': str(complex_path.relative_to(ROOT)), 'seed_scaffold_source_sha256': sha(complex_path), 'seed_source_chain': 'B', 'seed_cysteine_count': sequence.count('C'),
                  'seed_pose': pose,
                  'hotspot_source': f'BoltzGen predicted complex {complex_path.name} antigen A / binder B; closest matched-residue heavy-atom contacts in the predicted interface of an experimentally measured binder',
                  'hotspot_details': contacts,
                  'prepared_seed_is_known_binder': True,
                  'structural_evidence': {'original_antigen_cognate_VHH_complex': False, 'exact_prepared_pair_retains_experimentally_observed_coordinates': False, 'antigen_coordinates': 'experimental crystal structure (deposited)', 'binder_coordinates': 'BoltzGen prediction', 'complex_coordinates': 'BoltzGen prediction; pose rigidly transferred onto the crystal antigen frame', 'note': 'The seed complex is NOT an experimental complex structure. Only the antigen coordinates are experimental. Binding evidence is an external affinity measurement, not a structure.'},
                  'measurement_evidence': {'affinity_or_function_assay_performed': False, 'experimental_positive_or_negative_label_assigned': False, 'prepared_construct_binding_status': 'externally_measured_binder_on_campaign_target_protein; exact prepared crystal-construct pair not re-assayed'},
                  'external_binding_measurements': {'dataset': ADAPTYV_DATASET, 'dataset_revision': ADAPTYV_REVISION, 'summary_csv': str((STAGING / cfg['summary_csv']).relative_to(ROOT)), 'summary_csv_sha256': sha(STAGING / cfg['summary_csv']), 'design': cfg['design'], 'rows': [m | {'kd_nM': round(m['kd_m'] * 1e9, 4), 'method': 'SPR', 'vendor': 'Adaptyv', 'expression': 'medium', 'binding': True} for m in cfg['measurements']], 'best_kd_nM': cfg['best_kd_nm'], 'binding_strength': cfg['strength'], 'confidence': cfg['confidence'], 'sino_biological_followup': {'confirmed': cfg['sino_confirmed'], 'source': f'{SENSOGRAM_DATASET} sensograms/nanobody_sensograms.xlsx revision {SENSOGRAM_REVISION}'}, 'assay_target_note': 'Adaptyv/Sino assays used the BoltzGen campaign target protein (paper Table 11), not this exact crystal construct; kd values are external evidence for the binder/antigen pair, not a recreated measurement here.'},
                  'boltzgen_campaign': {'repo': BOLTZGEN_REPO, 'commit': BOLTZGEN_COMMIT, 'campaign_yaml': str(yaml_path.relative_to(ROOT)), 'campaign_yaml_sha256': sha(yaml_path), 'campaign_input': 'target chain A only; no binding-site specification; nanobody scaffold pool 7eow/7xl0/8coh/8z8v', 'hit_fasta': str(hit_fasta.relative_to(ROOT)), 'hit_fasta_sha256': sha(hit_fasta), 'paper': 'Stark et al., BoltzGen: Toward Universal Binder Design, bioRxiv 2025.11.20.689494 (v2)'},
                  'limitations': cfg['note'],
                  'source_files': local_sources,
                  'seed_sha256': sha(folder / 'seed-complex.pdb'), 'target_sha256': sha(folder / 'target.pdb'), 'sequence_sha256': sha(folder / 'antigen.fasta'), 'numbering_sha256': sha(output / 'numbering.json'),
                  'coordinate_transformation': 'Chain A: selected observed canonical crystal residues, model 1, heavy atoms/selected altloc, renumbered consecutively from 1; no internal gap filled or re-joined. Chain B: BoltzGen predicted binder chain, renumbered consecutively; rigid C-alpha transfer documented in seed_pose.'}
    provenance['prepared_cross_chain_geometry'] = {'minimum_heavy_atom_distance_angstrom': round(float(distances.min()), 4), 'atom_pairs_under_2_3_angstrom': int((distances < 2.3).sum()), 'is_scoring_gate': False}
    provenance['heavy_atom_completeness'] = atom_check
    provenance['ready_as_unmodified_full_atom_scoring_reference'] = atom_check['all_required_heavy_atoms_present']
    provenance['structural_evidence']['representation_note'] = 'Retained selected protein atom coordinates only; source waters, ligands, crystallization species and unselected chains are absent. The complex is a prediction; binding evidence is external SPR/BLI, not a recreated measurement.'
    item['input_provenance'] = provenance
    item['constraints'] = 'Fixed antigen A sequence and specified hotspot patch. Submit complete canonical A/B coordinates with a single IMGT-numberable VHH B. Optional initial seed; explore sequence, backbone and pose without a fixed mutation count. ' + cfg['note'] + ' The seed binder/antigen pair has external SPR binding evidence but its complex pose is a BoltzGen prediction, not an experimental structure. Do not optimize submitted coordinates against an AF3 output to game sc_rmsd.'
    save(folder / 'target.json', spec)
    save(folder / 'provenance.json', provenance)
    from biology.measure import validate_design, prediction_input
    from settings import load_context
    ctx = load_context(name, ROOT)
    validate_design({'sequence': sequence}, ctx['target'], folder / 'seed-complex.pdb')
    prediction_input(ROOT, protocol, item, {'sequence': sequence})
    inspection = folder / 'inspection'
    if not inspection.exists():
        subprocess.run([sys.executable, str(ROOT / 'src/tools.py'), '--target', name, '--workspace', str(ROOT), 'inspect', '--structure', str((folder / 'seed-complex.pdb').relative_to(ROOT)), '--output', str(inspection.relative_to(ROOT))], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    assert json.loads((inspection / 'result.json').read_text())['chain_sequences'] == {'A': seq(rs), 'B': sequence}
    (folder / 'README.md').write_text(f'# {cfg["name"]}\n\n{cfg["note"]}\n\nSeed kind: `predicted_complex_measured_binder`. Antigen {len(rs)} aa / binder {len(sequence)} aa; {sequence.count("C")} binder cysteines. Hotspots are new A-chain positions {hotspots}. Antigen/binder C-alpha superposition RMSD for the pose transfer: {round(sup.rms, 4)} angstrom over {len(pairs)} matched pairs.\n\nSource structures, campaign spec, exact residue maps, external affinity rows and hashes are preserved in `sources/` and `provenance.json`. Actual `numbering/` and `inspection/` tool calls passed. The seed complex is a BoltzGen prediction with external SPR binding evidence, not an experimental complex structure; no AF3/reward calculation was run in input preparation.\n')
    publish({'target': name, 'site': item['id'], 'validated': True, 'validated_at': datetime.now(timezone.utc).isoformat(), 'checks': {'load_context': True, 'inspect': True, 'number_complete_IMGT_VHH': True, 'validate_design': True, 'prediction_input_MSA_hash_query': True, 'continuous_backbones': True if target_check['continuous'] else 'declared_internal_break'}, 'antigen_length': len(rs), 'binder_length': len(sequence), 'seed_kind': 'predicted_complex_measured_binder', 'reward_version': spec['reward_version'], 'target_json_sha256': sha(folder / 'target.json'), 'seed_sha256': sha(folder / 'seed-complex.pdb'), 'msa_sha256': sha(msa), 'transfer_rmsd_angstrom': round(sup.rms, 5), 'measurement_evidence': provenance['measurement_evidence'], 'external_best_kd_nM': cfg['best_kd_nm'], 'prepared_cross_chain_geometry': provenance['prepared_cross_chain_geometry']})
    print(name, 'validated and published', len(rs), len(sequence), flush=True)


if __name__ == '__main__':
    if '--msa' in sys.argv:
        freeze_msa()
    else:
        for cfg in PANEL:
            if len(sys.argv) == 1 or cfg['id'] in sys.argv[1:]:
                prepare(cfg)
