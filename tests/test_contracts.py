import ast
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import typing
import unittest

from kangti.campaign.config import load_config
from kangti.records.inputs import snapshot_inputs, resolve_target
from kangti.io import digest, write_json
from kangti.scoring.rules import evaluate, validate_reward

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / 'resources/sources/germinal'


def upstream_filters():
    """Parse the pinned scalar YAML; no YAML runtime dependency is needed."""
    out, current = {}, None
    for line in (SOURCES / 'configs/filter/final/vhh_pdl1.yaml').read_text().splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if not line.startswith(' '):
            current = line.rstrip(':'); out[current] = {}
        else:
            key, value = line.strip().split(':', 1)
            out[current][key] = value.strip().strip("'\"") if key == 'operator' else json.loads(value)
    return out


class UpstreamRewardTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / 'research/configs/rewards/germinal-af3-v1.json').read_text())
        self.target = {'id': 'pdl1-test-fixture'}
        self.candidates = [{'id': 'fixture', 'sequence': 'ACDEFGHIK'}]
        self.values = {r['name']: r['threshold'] - 0.1 if r['op'] == 'lt' else
                       r['threshold'] + 0.1 if r['op'] == 'gt' else r['threshold']
                       for r in self.config['rules']}

    def measured(self):
        return {'reward_version': self.config['version'], 'provenance': {
            **self.config['required_provenance'], 'version': 'unit-fixture-not-biological',
            'candidate_sha256': digest(self.candidates), 'target_sha256': digest(self.target),
            'reward_sha256': digest(self.config), 'protocol_sha256': digest(self.config['measurement_protocol'])},
            'candidates': [{'id': 'fixture', 'metrics': dict(self.values),
                            'metric_models': {r['name']: r['model'] for r in self.config['rules'] if r.get('model')}}]}

    def score(self, measured=None):
        return evaluate(self.candidates, measured or self.measured(), self.config, 1, target=self.target)

    def test_source_hashes_and_exact_thresholds(self):
        manifest = json.loads((SOURCES / 'manifest.json').read_text())
        for item in manifest['files']:
            self.assertEqual(hashlib.sha256((SOURCES/item['path']).read_bytes()).hexdigest(), item['sha256'])
        mapping = {'lt': '<', 'le': '<=', 'gt': '>', 'ge': '>=', 'eq': '=='}
        ours = {r['name']: {'value': r['threshold'], 'operator': mapping[r['op']]} for r in self.config['rules']}
        self.assertEqual(ours, upstream_filters())

    def test_differential_boundaries_against_pinned_upstream_function(self):
        # Only this audited pure function executes; imports and structure predictors do not.
        module = ast.parse((SOURCES/'germinal/filters/filter_utils.py').read_text())
        fn = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == 'evaluate_filters')
        env = {'Tuple': typing.Tuple, 'Dict': typing.Dict}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), '<pinned-upstream>', 'exec'), env)
        oracle = env['evaluate_filters']; filters = upstream_filters(); baseline = dict(self.values)
        count = 0
        for rule in self.config['rules']:
            t = rule['threshold']
            points = [False, True] if type(t) is bool else [t - 0.0001, t, t + 0.0001]
            for value in points:
                with self.subTest(metric=rule['name'], value=value):
                    self.values = baseline | {rule['name']: value}
                    # Upstream score_interface and unaligned_rmsd round to 2 before aggregation.
                    two_decimals = {'sc_rmsd', 'surface_hydrophobicity', 'interface_shape_comp',
                                    'interface_hbonds', 'interface_hydrophobicity'}
                    rounded = {k: round(v, 2 if k in two_decimals else 4) if type(v) is float else v
                               for k, v in self.values.items()}
                    expected, _ = oracle(filters, rounded)
                    self.assertEqual(self.score()['candidates'][0]['status'] == 'pass', expected)
                    count += 1
        self.assertEqual(count, 44)

    def test_upstream_rounding_and_raw_value(self):
        self.values['external_plddt'] = 0.79996
        check = self.score()['candidates'][0]['checks']['external_plddt']
        self.assertEqual((check['status'], check['raw_value'], check['value']), ('pass', 0.79996, 0.8))

    def test_mismatched_metrics_cannot_be_replayed(self):
        for field in ('candidate_sha256', 'target_sha256', 'reward_sha256', 'protocol_sha256', 'definition_revision'):
            measured = self.measured(); measured['provenance'][field] = 'stale'
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.score(measured)

    def test_rosetta_rounds_before_final_aggregation(self):
        self.values['sc_rmsd'] = 5.9999
        check = self.score()['candidates'][0]['checks']['sc_rmsd']
        self.assertEqual((check['status'], check['value']), ('fail', 6.0))
        self.values['sc_rmsd'] = 5.9
        self.values['interface_shape_comp'] = 0.5999
        self.assertEqual(self.score()['candidates'][0]['checks']['interface_shape_comp']['status'], 'pass')

    def test_negative_geometry_and_training_admission(self):
        self.values['clashes'] = -1
        self.assertEqual(self.score()['candidates'][0]['status'], 'incomplete')
        self.assertFalse(self.score()['training_admission_allowed'])

    def test_invalid_rule_bounds(self):
        for changes in ({'minimum': 9, 'maximum': 2}, {'maximum': float('nan')}, {'maximum': 0.01}):
            cfg = copy.deepcopy(self.config); cfg['rules'][0].update(changes)
            with self.assertRaises(ValueError): validate_reward(cfg)


class ConfigurationAndInputTests(unittest.TestCase):
    def test_includes_and_cycles_and_conflicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_json(root/'a.json', {'worker_model': 'example'})
            write_json(root/'run.json', {'includes': ['a.json'], 'rounds': 2})
            cfg, sources = load_config(root, root/'run.json')
            self.assertEqual(cfg, {'worker_model': 'example', 'rounds': 2})
            self.assertEqual(len(sources), 2)
            write_json(root/'a.json', {'includes': ['run.json']})
            with self.assertRaises(ValueError): load_config(root, root/'run.json')
            write_json(root/'a.json', {'x': 1}); write_json(root/'b.json', {'x': 2})
            write_json(root/'run.json', {'includes': ['a.json', 'b.json']})
            with self.assertRaises(ValueError): load_config(root, root/'run.json')

    def test_input_snapshot_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root/'antigen.fasta').write_text('>fixture\nACDE\n')
            target = {'id': 'one', 'sequence_file': 'antigen.fasta'}; run = root/'runs/one'
            snapshot_inputs(root, run, [target]); (root/'antigen.fasta').write_text('changed')
            frozen = resolve_target(root, run, target)
            self.assertEqual(Path(frozen['sequence_path']).read_text(), '>fixture\nACDE\n')
            Path(frozen['sequence_path']).write_text('tampered')
            with self.assertRaises(ValueError): resolve_target(root, run, target)
