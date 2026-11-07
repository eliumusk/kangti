"""Read-only review of the completed paired pilot. No new reward or family gates.

Run from the repository with PYTHONPATH=src and assets/envs/biology/bin/python.
Each occurrence uses its earliest valid passing Evaluation within its frozen boundary.
Sequence-level summaries deduplicate across both arms; structural observations retain
all 194 session occurrences, including the 12 sequences independently found by both arms.
"""
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache
import csv
import hashlib
import json
import re

import numpy as np
from Bio.PDB import PDBParser
from Bio.Data.PDBData import protein_letters_3to1
from scipy.spatial.distance import cdist

from lab import Lab
from lab.discovery import Discovery, cdr_profile, edit_distance
from biology.numbering import mapping

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / 'runs/20261107-research-guide-feedback-2h-001'
OUT = Path(__file__).resolve().parent
parser = PDBParser(QUIET=True)


def distribution(values):
    x = np.asarray(list(values), dtype=float)
    return {'n': len(x), 'min': float(x.min()), 'median': float(np.median(x)),
            'max': float(x.max()), 'q25': float(np.quantile(x, .25)),
            'q75': float(np.quantile(x, .75))} if len(x) else {'n': 0}


@lru_cache(maxsize=512)
def load_structure(path):
    model = parser.get_structure('review', str(path))[0]
    assert list(model.child_dict) == ['A', 'B']
    result = {}
    for chain in model:
        residues = list(chain)
        assert all(r.id == (' ', i, ' ') for i, r in enumerate(residues, 1))
        atoms = [(i, a) for i, r in enumerate(residues, 1) for a in r
                 if a.element not in ('H', 'D')]
        result[chain.id] = {
            'sequence': ''.join(protein_letters_3to1[r.resname] for r in residues),
            'ca': np.asarray([r['CA'].coord for r in residues], dtype=float),
            'heavy': np.asarray([a.coord for _, a in atoms], dtype=float),
            'residue_index': np.asarray([i for i, _ in atoms]),
        }
    return result


def contacts(structure, threshold):
    a, b = structure['A'], structure['B']
    pairs = np.argwhere(cdist(a['heavy'], b['heavy']) < threshold)
    return {(int(a['residue_index'][i]), int(b['residue_index'][j])) for i, j in pairs}


def overlap(left, right):
    return len(left & right) / len(left | right) if left | right else 1.


def fit(moving, fixed):
    mc, fc = moving.mean(0), fixed.mean(0)
    u, _, vt = np.linalg.svd((moving - mc).T @ (fixed - fc))
    correction = np.eye(3)
    correction[-1, -1] = np.linalg.det(u @ vt)
    rotation = u @ correction @ vt
    translation = fc - mc @ rotation
    return rotation, translation


def rmsd(a, b):
    return float(np.sqrt(np.mean(np.sum((a - b) ** 2, axis=1))))


def structure_stats(path, reference, cdr3_positions):
    structure = load_structure(str(path))
    assert structure['A']['sequence'] == reference['A']['sequence']
    assert len(structure['B']['ca']) == len(reference['B']['ca'])
    rot, trans = fit(structure['A']['ca'], reference['A']['ca'])
    result = {'target_ca_rmsd': rmsd(structure['A']['ca'] @ rot + trans, reference['A']['ca']),
              'binder_ca_rmsd_after_target_fit': rmsd(structure['B']['ca'] @ rot + trans, reference['B']['ca'])}
    idx = np.asarray(cdr3_positions) - 1
    result['cdr3_ca_rmsd_after_target_fit'] = rmsd(structure['B']['ca'][idx] @ rot + trans, reference['B']['ca'][idx])
    for threshold in (4, 5, 6):
        cp, rp = contacts(structure, threshold), contacts(reference, threshold)
        epitope, ref_epitope = {a for a, _ in cp}, {a for a, _ in rp}
        result[f'epitope_jaccard_{threshold}A'] = overlap(epitope, ref_epitope)
        result[f'residue_contact_jaccard_{threshold}A'] = overlap(cp, rp)
        if threshold == 5:
            result['target_contacts_5A'] = sorted(epitope)
            result['residue_contacts_5A'] = sorted(cp)
            result['seed_epitope_retained_fraction_5A'] = len(epitope & ref_epitope) / len(ref_epitope)
            result['new_epitope_residues_vs_seed_5A'] = sorted(epitope - ref_epitope)
            indices = np.asarray(sorted(ref_epitope)) - 1
            ir, it = fit(structure['A']['ca'][indices], reference['A']['ca'][indices])
            result['binder_ca_rmsd_after_seed_interface_fit'] = rmsd(structure['B']['ca'] @ ir + it, reference['B']['ca'])
    return result


def seq_stats(seq, numbering, seed_seq, seed_numbering):
    numbered = mapping(seq, numbering['raw'])
    profile = cdr_profile(seq, numbering)
    indices = set(numbered['cdr_positions'])
    def residue_map(annotation):
        return {(p, ins): aa for (p, ins), aa in annotation['raw']['numbering'] if aa != '-'}
    numbered_map, seed_map = residue_map(numbering), residue_map(seed_numbering)
    frame = lambda p: not (27 <= p <= 38 or 56 <= p <= 65 or 105 <= p <= 117)
    frame_keys = {key for key in numbered_map.keys() | seed_map.keys() if frame(key[0])}
    frame_changes = [{'imgt': str(p) + ins.strip(), 'from': seed_map.get((p, ins), '-'),
                      'to': numbered_map.get((p, ins), '-')}
                     for p, ins in sorted(frame_keys) if numbered_map.get((p, ins)) != seed_map.get((p, ins))]
    # Sequons are sequence flags, not measured glycosylation or automatic exclusions.
    sequons = [{'start': i + 1, 'motif': seq[i:i+3], 'overlaps_cdr': any(j in indices for j in range(i+1, i+4))}
               for i in range(len(seq)-2) if re.fullmatch('N[^P][ST]', seq[i:i+3])]
    return {'cdrs': dict(zip(('cdr1', 'cdr2', 'cdr3'), profile)),
            'cdr_lengths': list(map(len, profile)), 'full_sequence_edits_to_seed': edit_distance(seq, seed_seq),
            'framework_changes_imgt': frame_changes,
            'extra_cysteines_imgt': [str(p)+ins.strip() for (p, ins), aa in numbered_map.items()
                                     if aa == 'C' and p not in (23, 104)],
            'canonical_cysteines_retained': all(numbered_map.get((p, ' ')) == 'C' for p in (23, 104)),
            'sequons': sequons, 'cdr_positions': sorted(indices), 'cdr3_positions': numbered['cdr3_positions']}


def main():
    analysis = json.loads((RUN/'analysis.json').read_text())
    first = Lab.open(Path(analysis['sessions'][0]['campaign']))
    first_state = first.store.read_at(analysis['sessions'][0]['boundary'])
    seed_id = first.seed()['candidate_id']
    seed_seq = first_state[seed_id].sequence
    seed_evaluation = min((o for o in first_state.values() if o.kind == 'evaluation' and
                           o.candidate_id == seed_id and o.verdict == 'pass'), key=lambda e: e.created_at)
    seed_dir = first.workspace.path(seed_evaluation.source['outputs']['output']) / 'candidates' / seed_id
    seed_numbering = json.loads((seed_dir/'numbering.json').read_text())
    seed_reference = load_structure(str(first.workspace.path(first_state[first.seed()['structure_id']].path)))
    assert seed_reference['B']['sequence'] == seed_seq
    rows = []
    for session in analysis['sessions']:
        lab = Lab.open(Path(session['campaign']))
        state = lab.store.read_at(session['boundary'])
        discovery = Discovery(lab, state)
        for detail in session['new_pass_details']:
            cid, seq = detail['candidate_id'], detail['sequence']
            evaluation = min((e for e in state.values() if e.kind == 'evaluation' and e.candidate_id == cid
                              and e.verdict == 'pass' and discovery.local.valid(e)), key=lambda e: e.created_at)
            directory = lab.workspace.path(evaluation.source['outputs']['output']) / 'candidates' / cid
            numbering = json.loads((directory/'numbering.json').read_text())
            ss = seq_stats(seq, numbering, seed_seq, seed_numbering)
            assert ss['cdrs'] == detail['cdrs']
            assert load_structure(str(directory/'prediction.pdb'))['B']['sequence'] == seq
            assert load_structure(str(directory/'design.pdb'))['B']['sequence'] == seq
            origin = next(o for o in detail['origins'] if o['method'] not in ('structure.repack', 'prepare'))
            row = {'pair': session['pair'], 'arm': session['arm'], 'candidate_id': cid, 'sequence': seq,
                   'method': origin['method'], 'source_category': origin['source'].get('category'),
                   'origins': detail['origins'], 'evaluation_id': evaluation.id,
                   'design_structure_id': evaluation.structure_id, 'campaign': session['campaign'],
                   'numbering_path': str(directory/'numbering.json'), 'prediction_path': str(directory/'prediction.pdb'),
                   'design_path': str(directory/'design.pdb'),
                   'nearest_initial_pass': detail['nearest'],
                   'metrics': {k: v['value'] for k, v in evaluation.checks.items()},
                   **ss, 'prediction_vs_seed': structure_stats(directory/'prediction.pdb', seed_reference, ss['cdr3_positions']),
                   'design_vs_seed': structure_stats(directory/'design.pdb', seed_reference, ss['cdr3_positions'])}
            rows.append(row)
        print('reviewed', session['pair'], session['arm'], len(session['new_pass_details']), flush=True)

    groups = defaultdict(list)
    for row in rows:
        groups[row['sequence']].append(row)
    unique = [occurrences[0] for occurrences in groups.values()]
    nearest_distances = []
    for row in unique:
        a = tuple(row['cdrs'].values())
        other = [(sum(edit_distance(x, y) for x, y in zip(a, r['cdrs'].values())), r['candidate_id'])
                 for r in unique if r['sequence'] != row['sequence']]
        distance, nearest = min(other)
        nearest_distances.append(distance)
        row['nearest_other_new_pass'] = {'candidate_id': nearest, 'cdr_total_edits': distance}
    sequence_summary = {
        'session_occurrences': len(rows), 'unique_sequences_both_arms': len(unique),
        'shared_between_arms': sum(len({r['arm'] for r in rs}) > 1 for rs in groups.values()),
        'lengths': dict(Counter(len(r['sequence']) for r in unique)),
        'cdr_length_combinations': dict(Counter('/'.join(map(str, r['cdr_lengths'])) for r in unique)),
        'unique_cdr1': len({r['cdrs']['cdr1'] for r in unique}),
        'unique_cdr2': len({r['cdrs']['cdr2'] for r in unique}),
        'unique_cdr3': len({r['cdrs']['cdr3'] for r in unique}),
        'unique_cdr_tuples': len({tuple(r['cdrs'].values()) for r in unique}),
        'cdr3_position_counts': [dict(Counter(r['cdrs']['cdr3'][i] for r in unique)) for i in range(12)],
        'has_GRAF_in_cdr3': sum('GRAF' in r['cdrs']['cdr3'] for r in unique),
        'cdr3_ends_Y': sum(r['cdrs']['cdr3'].endswith('Y') for r in unique),
        'full_sequence_distance_to_seed': distribution(r['full_sequence_edits_to_seed'] for r in unique),
        'framework_mutated': sum(bool(r['framework_changes_imgt']) for r in unique),
        'framework_change_counts': distribution(len(r['framework_changes_imgt']) for r in unique),
        'extra_cysteine_sequences': sum(bool(r['extra_cysteines_imgt']) for r in unique),
        'canonical_cysteines_missing': sum(not r['canonical_cysteines_retained'] for r in unique),
        'cdr_sequon_sequences': sum(any(s['overlaps_cdr'] for s in r['sequons']) for r in unique),
        'any_sequon_sequences': sum(bool(r['sequons']) for r in unique),
        'nearest_other_pass_cdr_distance': distribution(nearest_distances),
        'nearest_other_pass_cdr_distance_counts': dict(Counter(nearest_distances))}
    structure_summary = {arm: {k: distribution(r['prediction_vs_seed'][k] for r in rows if arm == 'all' or r['arm'] == arm)
                              for k in rows[0]['prediction_vs_seed'] if isinstance(rows[0]['prediction_vs_seed'][k], (int, float))}
                         for arm in ('all', 'standard', 'discovery')}
    summary = {'input_analysis_sha256': hashlib.sha256((RUN/'analysis.json').read_bytes()).hexdigest(),
               'method': __doc__, 'sequence': sequence_summary, 'structure_prediction_vs_original_seed': structure_summary,
               'seed_prediction_vs_original_seed': structure_stats(seed_dir/'prediction.pdb', seed_reference, seed_numbering['cdr3_positions']),
               'seed_sequence': seed_seq, 'seed_cdrs': dict(zip(('cdr1','cdr2','cdr3'), cdr_profile(seed_seq,seed_numbering))),
               'seed_metrics': {k: v['value'] for k,v in seed_evaluation.checks.items()},
               'source_run': str(RUN), 'occurrences': rows}
    (RUN/'pass-panel-analysis.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n')
    (OUT/'summary.json').write_text(json.dumps({k:v for k,v in summary.items() if k != 'occurrences'},
                                              ensure_ascii=False, indent=2)+'\n')
    columns = ['candidate_id','arms','occurrences','sequence','cdr1','cdr2','cdr3','full_edits_to_seed',
               'framework_edits','extra_cys','cdr_sequons','nearest_initial_pass_cdr_edits',
               'nearest_other_new_pass_cdr_edits','pdockq2','iptm','ipsae','shape_comp','sc_rmsd',
               'predicted_binder_rmsd_to_seed_A','epitope_jaccard_5A','methods','example_campaign','evaluation_id']
    with (OUT/'candidates.tsv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=columns, delimiter='\t'); writer.writeheader()
        for row in sorted(unique, key=lambda r:r['candidate_id']):
            occurrences = groups[row['sequence']]
            writer.writerow({'candidate_id':row['candidate_id'],'arms':','.join(sorted({r['arm'] for r in occurrences})),
                'occurrences':len(occurrences),'sequence':row['sequence'],**row['cdrs'],
                'full_edits_to_seed':row['full_sequence_edits_to_seed'],'framework_edits':len(row['framework_changes_imgt']),
                'extra_cys':','.join(row['extra_cysteines_imgt']),'cdr_sequons':','.join(s['motif']+'@'+str(s['start']) for s in row['sequons'] if s['overlaps_cdr']),
                'nearest_initial_pass_cdr_edits':row['nearest_initial_pass']['total_cdr_edits'],
                'nearest_other_new_pass_cdr_edits':row['nearest_other_new_pass']['cdr_total_edits'],
                'pdockq2':row['metrics']['pdockq2'],'iptm':row['metrics']['external_iptm'],'ipsae':row['metrics']['ipsae'],
                'shape_comp':row['metrics']['interface_shape_comp'],'sc_rmsd':row['metrics']['sc_rmsd'],
                'predicted_binder_rmsd_to_seed_A':round(row['prediction_vs_seed']['binder_ca_rmsd_after_target_fit'],3),
                'epitope_jaccard_5A':round(row['prediction_vs_seed']['epitope_jaccard_5A'],3),
                'methods':','.join(sorted({r['method'] for r in occurrences})),
                'example_campaign':row['campaign'],'evaluation_id':row['evaluation_id']})
    print(json.dumps({'sequence':sequence_summary, 'structures':structure_summary, 'seed_comparison':summary['seed_prediction_vs_original_seed']},ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
