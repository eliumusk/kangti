"""Compare frozen calibration evidence without changing thresholds or labels.

This reports development-panel diagnostics, never a binding probability or a
full Reward result when the design reference is unavailable.
"""
import argparse
import copy
import hashlib
import json
import operator
from pathlib import Path

OPS = {'ge': operator.ge, 'gt': operator.gt, 'le': operator.le, 'lt': operator.lt, 'eq': operator.eq}


def read(path):
    return json.loads(path.read_text())


def load_audit(root, protocol, run):
    audit = read(protocol/'selection-audit'/run.name/'audit.json')
    remote_root = Path(read(run/'diagnostic-config.json')['server_root'])
    rows = audit['rows']
    assert len({(r['case'], r['seed']) for r in rows}) == len(rows)
    for row in rows:
        for artifact in row['native_files'].values():
            path = root / Path(artifact['path']).relative_to(remote_root)
            assert hashlib.sha256(path.read_bytes()).hexdigest() == artifact['sha256'], path
    return audit


def count(rows, cases, field):
    subset = [r for r in rows if r['case'] in cases]
    return {str(seed): {'pass': sum(bool(r[field]) for r in subset if r['seed']==seed),
                        'total': sum(r['seed']==seed for r in subset)}
            for seed in sorted({r['seed'] for r in subset})}


def report(root, baseline, protocol, mutants):
    audits = {run.name: load_audit(root, protocol, run) for run in (baseline, protocol, mutants)}
    # Direct comparison of complete AF3 JSON, not only a declared protocol name.
    for case in read(protocol/'diagnostic-config.json')['cases']:
        before = read(baseline/'predictions'/case['id']/'input.json')
        after = read(protocol/'predictions'/case['id']/'input.json')
        aligned = copy.deepcopy(after)
        msa = aligned['sequences'][0]['protein']['unpairedMsa']
        assert msa and not before['sequences'][0]['protein']['unpairedMsa']
        aligned['sequences'][0]['protein']['unpairedMsa'] = ''
        assert aligned == before, 'MSA ablation changed another AF3 input field'
    for case in read(mutants/'diagnostic-config.json')['cases']:
        before = read(protocol/'predictions'/case['binder_id']/'input.json')
        after = read(mutants/'predictions'/case['id']/'input.json')
        aligned = copy.deepcopy(after)
        a, b = before['sequences'][0]['protein'], aligned['sequences'][0]['protein']
        assert sum(x!=y for x,y in zip(a['sequence'],b['sequence'])) == 1
        am, bm = a['unpairedMsa'].splitlines(), b['unpairedMsa'].splitlines()
        assert am[2:] == bm[2:] and bm[1] == b['sequence']
        b['sequence'], b['unpairedMsa'] = a['sequence'], a['unpairedMsa']
        assert aligned == before, 'Mutant challenge changed another AF3 input field'
    labels = read(mutants/'assay-labels.json')['rows']
    label_by_id = {r['case']: r for r in labels}
    wt = {r['case'] for r in labels if r['label']=='published_binder'}
    negative = {r['case'] for r in labels if r['label']=='published_assay_nonbinder'}
    assert len(wt)==7 and len(negative)==11
    rules = read(root/'research/configs/rewards/pdl1-live-v1.json')['rules']
    original, target_msa, mutant = [audits[r.name]['rows'] for r in (baseline,protocol,mutants)]
    geometry_config = read(mutants/'geometry-config.json')
    combined = []
    for row in target_msa + mutant:
        if row['case'] not in label_by_id or row['seed'] != geometry_config['seed']:
            continue
        geometry = read(mutants/'geometry'/row['case']/'geometry.json')
        assert geometry['prediction_sha256'] == row['native_files']['structure']['sha256']
        assert geometry['selected_sample']==row['selected_sample']
        metrics = row['metrics'] | geometry['metrics']
        assert set(metrics)=={r['name'] for r in rules}-{'sc_rmsd'}
        failed = [r['name'] for r in rules if r['name'] in metrics and
                  not OPS[r['op']](round(metrics[r['name']],r.get('rounding_decimals',4)),r['threshold'])]
        combined.append({'case':row['case'],'seed':row['seed'],'label':label_by_id[row['case']]['label'],
                         'parent_group':label_by_id[row['case']]['parent_group'],'metrics':metrics,
                         'fourteen_available_rules_pass':not failed,'failed_rules':failed,
                         'missing_rules':['sc_rmsd'],'full_reward_pass':None,
                         'paper_hotspot_diagnostic':geometry['paper_hotspot_diagnostic']})
    assert len(combined)==28
    matched = []
    wt_scores = {(r['case'],r['seed']):r for r in target_msa}
    for row in mutant:
        label = label_by_id[row['case']]
        reference = wt_scores[(f"germinal-{label['binder']}",row['seed'])]
        matched.append({'case':row['case'],'seed':row['seed'],'label':label['label'],
                        'parent_group':label['parent_group'], 'metrics':row['metrics'],
                        'six_confidence_rules_pass':row['six_confidence_rules_pass'],
                        'delta_from_matched_wt':{k:row['metrics'][k]-v for k,v in reference['metrics'].items()}})
    return {'status':'completed_development_diagnostic','scientifically_calibrated':False,
        'recommendation':'Target MSA is supported for this structural screen; confidence gates alone are not a binding classifier. Do not promote as validated Reward or resume autonomous search on this evidence alone.',
        'af3_input_single_factor_comparison_verified':True,'thresholds_fitted':False,
        'six_gate_wt_no_msa':count(original,wt,'six_confidence_rules_pass'),
        'six_gate_wt_target_msa':count(target_msa,wt,'six_confidence_rules_pass'),
        'six_gate_assay_nonbinder_falsepasses':count(mutant,negative,'six_confidence_rules_pass'),
        'fourteen_gate_wt':count(combined,wt,'fourteen_available_rules_pass'),
        'fourteen_gate_assay_nonbinder_falsepasses':count(combined,negative,'fourteen_available_rules_pass'),
        'scope':{'wt_binders':7,'parent_design_groups':4,'mutant_pairs':21,'explicit_assay_nonbinders':11,
                 'unstarred_good_fit_mutants':8,'uncertain_unstarred_mutants':2,'independent_final_holdout':False,
                 'predictive_binding_probability':None,'full_reward_evaluated_on_panel':False,
                 'geometry_cdr_annotation':geometry_config['cdr_annotation'],
                 'task_hotspots':geometry_config['task_hotspots'],
                 'construct_limit':'Computational PD-L1 domain matches pinned author PDB. Full tagged assay construct not completely reconstructed; this is not a full paper reproduction.'},
        'selection_corrections':{k:v['selection_corrections'] for k,v in audits.items()},
        'corrected_wt_confidence_rows':target_msa,'matched_mutant_rows':matched,'fourteen_metric_rows':combined}


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    for arg in ('baseline','protocol','mutants','output'):
        parser.add_argument('--'+arg,type=Path,required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    result = report(root, root/args.baseline, root/args.protocol, root/args.mutants)
    with (root/args.output).open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k.startswith('six_gate') or k.startswith('fourteen_gate')},indent=2))
