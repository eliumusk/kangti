"""Exercise public evaluation, cached physics, attribution and session feedback."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, redirect_stdout
from copy import deepcopy
import io
from pathlib import Path
import shutil
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from lab import Lab
from lab.facts import summarize
from lab.api import dispatch
from lab.cli import main
from lab.jobs import Jobs
from lab.operations import Operations
from lab.transparency import NOTE_WARNING
from kernel.utils import read_json, write_json


def shift_binder(source, output, distance):
    lines = []
    for line in Path(source).read_text().splitlines(True):
        if line.startswith(('ATOM  ', 'HETATM')) and line[21] == 'B':
            line = line[:30] + f'{float(line[30:38]) + distance:8.3f}' + line[38:]
        lines.append(line)
    Path(output).write_text(''.join(lines))


class TransparencyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.lab = Lab.initialize(Path(self.temp.name) / 'campaign', 'arc-nl', 'arc-nl-vhh-exploration', kind='test')
        self.exp = self.lab.start_experiment('Two designs of the same sequence')
        self.seed = self.lab.get(self.lab.seed()['structure_id'])
        self.sequence = self.seed.chains['B']
        first = self.lab.register_batch(self.exp.id, 'structure.repack', [
            {'sequence': self.sequence, 'structure_file': self.seed.path, 'parent_structure_id': self.seed.id}],
            source={'tool': 'design'})
        self.first = first.items[0]['structure_id']
        shift_binder(self.lab.workspace.path(self.seed.path), self.lab.workspace.path('scratch/pose.pdb'), 1.)
        second = self.lab.register_batch(self.exp.id, 'structure.perturb', [
            {'sequence': self.sequence, 'structure_file': 'scratch/pose.pdb', 'parent_structure_id': self.first}],
            source={'tool': 'perturb'})
        self.second = second.items[0]['structure_id']
        self.context = self.lab.workspace.context()
        self.protocol = self.context['reward']['measurement_protocol']
        self.cfg = self.context['calculator']
        self.values = {}
        for rule in self.context['reward']['rules']:
            threshold = rule['threshold']
            self.values[rule['name']] = (threshold if isinstance(threshold, bool) else
                threshold - .1 if rule['op'] in {'lt', 'le'} else threshold + .01)
        self.values['clashes'] = 0
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.gpu = self.stack.enter_context(patch('biology.predict.predict_batch', side_effect=self.native_prediction))
        self.numbering = self.stack.enter_context(patch('biology.measure.number_sequence', side_effect=self.number))
        self.stack.enter_context(patch('biology.measure.confidence_metrics', return_value=(
            {k: v for k, v in self.values.items() if k.startswith('external_')}, [])))
        self.stack.enter_context(patch('biology.measure.inspect_structure', return_value={'protein_sequences': self.seed.chains}))
        self.ipsae = self.stack.enter_context(patch('biology.measure.ipsae', side_effect=self.pair_metrics))
        self.stack.enter_context(patch('biology.measure.cif_to_pdb', side_effect=shutil.copyfile))
        self.geometry = self.stack.enter_context(patch('biology.geometry.prediction_geometry', side_effect=self.prediction_geometry))
        self.stack.enter_context(patch('biology.geometry.upstream', return_value=SimpleNamespace(
            align_pdbs=lambda *args: None, unaligned_rmsd=self.rmsd)))
        self.stack.enter_context(patch('biology.measure._geometry_pool', return_value=None))
        self.stack.enter_context(patch('pyrosetta.init'))
        self.stack.enter_context(patch('biology.measure.install_cancellation', return_value=(threading.Event(), {})))
        self.stack.enter_context(patch('biology.measure.restore_handlers'))

        def call(ops, name, params):
            self.assertEqual(name, 'reward')
            from biology.operations import reward
            output = ops.lab.workspace.path(params['output'])
            output.mkdir(parents=True, exist_ok=True)
            report = reward(ops.lab.workspace.context(), params, output)
            return report, {'tool': 'reward', 'outputs': {'output': params['output']}}
        self.stack.enter_context(patch.object(Operations, '_call', call))

    def number(self, root, toolbox, sequence, directory):
        value = {'cdr_positions': [27, 56, 105], 'cdr3_positions': [105],
                 'raw': {'chain_type': 'H', 'scheme': 'imgt',
                         'numbering': [[[i, ' '], aa] for i, aa in enumerate(sequence, 1)]}}
        write_json(directory / 'numbering.json', value)
        return value

    def native_prediction(self, root, cfg, protocol, target, jobs, directory, **kwargs):
        directory.mkdir(parents=True, exist_ok=True)
        result = {}
        for name, _ in jobs:
            paths = {'structure': directory / (name + '.pdb'),
                     'full_data': directory / (name + '-full.json'), 'summary': directory / (name + '-summary.json')}
            shift_binder(self.lab.workspace.path(self.seed.path), paths['structure'], 3.)
            write_json(paths['full_data'], {})
            write_json(paths['summary'], {})
            result[name] = {'paths': paths, 'ranking': [{'seed': 1, 'sample': 0, 'ranking_score': .9}]}
        return result, {'elapsed_seconds': 1.}

    def prediction_geometry(self, root, prediction, target, protocol, directory):
        from biology.measure import GEOMETRY_RULES
        directory.mkdir(parents=True)
        relaxed = directory / 'relaxed.pdb'
        shutil.copyfile(prediction, relaxed)
        return {k: self.values[k] for k in GEOMETRY_RULES if k != 'sc_rmsd'}, {'relaxed_pdb': str(relaxed)}

    def pair_metrics(self, root, cfg, paths, directory, *chains):
        directory.mkdir(parents=True)
        table = directory / 'ipsae.txt'
        table.write_text('test pair metrics')
        return {k: self.values[k] for k in ('ipsae', 'pdockq2')}, {'table': str(table)}

    @staticmethod
    def rmsd(left, right, *chains):
        def x(path):
            return next(float(line[30:38]) for line in Path(path).read_text().splitlines()
                        if line.startswith('ATOM') and line[21] == 'B')
        return abs(x(left) - x(right))

    def evaluate(self, *ids):
        return Operations(self.lab).run({'operation': 'evaluate.v4', 'experiment': self.exp.id, 'refs': list(ids)})['data']

    def test_two_poses_share_prediction_and_only_recompute_consistency(self):
        one, two = self.evaluate(self.first), self.evaluate(self.second)
        self.assertEqual(self.gpu.call_count, 1)
        self.assertEqual(self.numbering.call_count, 1)
        self.assertEqual(self.ipsae.call_count, 1)
        self.assertEqual(self.geometry.call_count, 1)
        self.assertFalse(one['evaluations'][0]['prediction_reused'])
        self.assertTrue(two['evaluations'][0]['prediction_reused'])
        self.assertFalse(two['evaluation_reused'])
        self.assertEqual(one['evaluations'][0]['prediction_id'], two['evaluations'][0]['prediction_reused_from'])
        self.assertIn('[SHARED PREDICTION]', str(two['messages']))
        self.assertEqual(len(self.lab.list('prediction')), 1)
        result = dispatch(self.lab, {'action': 'show', 'payload': {'kind': 'results', 'ids': [self.first, self.second], 'limit': 1}})
        summary = result['summary']
        self.assertEqual((summary['passed_structures'], summary['unique_pass_candidates'], summary['unique_parent_backbones']), (2, 1, 1))
        self.assertEqual(len(result['rows']), 1)
        row = result['rows'][0]
        self.assertEqual(row['design_input']['generation_method'], 'repack (fixed backbone)')
        self.assertEqual(row['design_input']['source_structure_id'], self.seed.id)
        self.assertEqual(row['model_prediction']['input_type'], 'sequence_only')
        self.assertNotIn('sc_rmsd', row['model_prediction']['metrics'])
        evaluations = self.lab.list('evaluation')
        self.assertEqual([e.checks['sc_rmsd']['value'] for e in evaluations], [3., 2.])
        self.assertEqual(summarize(self.lab)['unique_pass_candidates'], 1)

    def test_exact_replay_and_cli_idempotency_expose_cache_hit_in_all_formats(self):
        from lab.views import table

        def start(jobs, jid):
            job = jobs.get(jid)
            result = Operations(jobs.lab).run(job.request, jid)
            jobs.update(jid, execution='succeeded', phase='succeeded', result=result['data'], production='produced')
        with patch.object(Jobs, 'start', start):
            for fmt in ('json', 'compact', 'brief', 'table'):
                out = io.StringIO()
                with redirect_stdout(out):
                    code = main(['--root', str(self.lab.workspace.root), 'evaluate', '--experiment', self.exp.id,
                                 '--input', self.first, '--wait', '1', '--format', fmt])
                self.assertEqual(code, 0, out.getvalue())
                if fmt != 'json':
                    self.assertIn('[CACHE HIT]', out.getvalue())
        self.assertEqual(self.gpu.call_count, 1)
        self.assertEqual(len(self.lab.list('evaluation')), 1)
        replay = self.evaluate(self.first)
        self.assertTrue(replay['evaluation_reused'])
        rows = dispatch(self.lab, {'action': 'show', 'payload': {'kind': 'results', 'ids': [self.first]}})
        self.assertTrue(rows['rows'][0]['evaluation_reused'])
        self.assertIn('sequence_only', table(rows))

    def test_simultaneous_pose_panels_do_not_duplicate_gpu_or_prediction_objects(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(self.evaluate, [self.first, self.second]))
        self.assertEqual(self.gpu.call_count, 1)
        self.assertEqual(self.geometry.call_count, 1)
        self.assertEqual(len(self.lab.list('prediction')), 1)
        self.assertEqual(len(self.lab.list('evaluation')), 2)
        self.assertEqual(sum(r['evaluations'][0]['prediction_reused'] for r in results), 1)

    def test_notes_and_conclusions_remain_separate_from_objective_facts(self):
        self.lab.note(self.exp.id, 'Second binding mode is impossible')
        self.lab.close_experiment(self.exp.id, 'Do not explore further')
        for kind in ('summary', 'history'):
            result = dispatch(self.lab, {'action': 'show', 'payload': {'kind': kind}})
            self.assertNotIn('Second binding mode is impossible', str(result))
            self.assertNotIn('Do not explore further', str(result))
        journal = dispatch(self.lab, {'action': 'show', 'payload': {
            'kind': 'journal', 'ids': [self.lab.campaign.id], 'limit': 10}})
        self.assertEqual(journal['warning'], NOTE_WARNING)
        self.assertIn('Second binding mode is impossible', str(journal))

    def test_loop_warning_is_session_scoped_and_resets_on_real_changes(self):
        command = {'action': 'show', 'payload': {'kind': 'target'}}
        for _ in range(2):
            self.assertNotIn('loop_warning', dispatch(self.lab, command, session_id='a'))
        warning = dispatch(self.lab, command, session_id='a')['loop_warning']
        self.assertEqual(warning['consecutive_count'], 3)
        self.assertNotIn('loop_warning', dispatch(self.lab, command, session_id='b'))
        self.lab.note(self.exp.id, 'New observation')
        self.assertNotIn('loop_warning', dispatch(self.lab, command, session_id='a'))
        dispatch(self.lab, {'action': 'tools', 'payload': {}}, session_id='a')
        self.assertNotIn('loop_warning', dispatch(self.lab, command, session_id='a'))

    def test_cache_identity_excludes_pose_but_includes_sequences_and_predictor_conditions(self):
        from biology.prediction_cache import identity
        root, target = self.context['root'], self.context['target']
        candidate = {'sequence': self.sequence, 'structure_file': 'a.pdb'}
        key = identity(root, self.cfg, self.protocol, target, candidate)
        self.assertEqual(key, identity(root, self.cfg, self.protocol, target, candidate | {'structure_file': 'b.pdb'}))
        self.assertNotEqual(key, identity(root, self.cfg, self.protocol | {'num_recycles': 1}, target, candidate))
        self.assertNotEqual(key, identity(root, self.cfg, self.protocol | {'af3_seeds': [1234]}, target, candidate))
        self.assertNotEqual(key, identity(root, self.cfg, self.protocol, target, candidate | {'sequence': 'A' + self.sequence[1:]}))
        other_cfg = deepcopy(self.cfg)
        other_cfg['af3_weights']['sha256'] = 'different'
        self.assertNotEqual(key, identity(root, other_cfg, self.protocol, target, candidate))
        self.assertEqual(key, identity(root, self.cfg, self.protocol, target | {'hotspots': [1]}, candidate))
        no_msa = {k: v for k, v in self.protocol.items() if k != 'target_msa'} | {'msa_mode': 'none'}
        bare = identity(root, self.cfg, no_msa, target, candidate)
        self.assertNotEqual(bare, identity(root, self.cfg, no_msa, target | {'chain_sequences': {'A': 'ACDE'}}, candidate))
        self.assertNotEqual(key, bare)

    def test_failed_prediction_is_not_committed_and_next_pose_can_retry(self):
        self.gpu.side_effect = RuntimeError('GPU prediction interrupted')
        failed = self.evaluate(self.first)
        self.assertEqual(list(failed['verdicts'].values()), ['incomplete'])
        self.assertFalse(list((self.lab.workspace.root / 'artifacts/prediction-cache/af3').glob('*/prediction.json')))
        self.gpu.side_effect = self.native_prediction
        recovered = self.evaluate(self.second)
        self.assertEqual(list(recovered['verdicts'].values()), ['pass'])
        self.assertEqual(self.gpu.call_count, 2)

    def test_job_heartbeats_do_not_reset_loop_warning_but_phase_changes_do(self):
        jobs = Jobs(self.lab)
        job = jobs.submit({'operation': 'inspect.input', 'refs': [self.first]}, launch=False)
        command = {'action': 'job.show', 'payload': {'id': job.id}}
        dispatch(self.lab, command, session_id='poller')
        dispatch(self.lab, command, session_id='poller')
        jobs.update(job.id, heartbeat_at='2026-11-08T00:00:01+00:00')
        self.assertIn('loop_warning', dispatch(self.lab, command, session_id='poller'))
        jobs.update(job.id, phase='new-stage')
        self.assertNotIn('loop_warning', dispatch(self.lab, command, session_id='poller'))

    def test_cancellation_while_waiting_for_prediction_does_not_start_gpu(self):
        from biology.prediction_cache import predict_batch
        cancel = threading.Event()
        cancel.set()
        with self.assertRaises(InterruptedError):
            predict_batch(self.context['root'], self.cfg, self.protocol, self.context['target'],
                          [('cancelled', {'sequence': self.sequence})],
                          self.lab.workspace.root / 'scratch/cancelled',
                          self.lab.workspace.root / 'artifacts/prediction-cache/af3', cancel=cancel)
        self.gpu.assert_not_called()

    def test_corrupt_cache_is_not_reused_or_silently_recomputed(self):
        self.evaluate(self.first)
        manifest = next((self.lab.workspace.root / 'artifacts/prediction-cache/af3').glob('*/prediction.json'))
        entry = read_json(manifest)
        (manifest.parent / entry['files']['structure']['path']).write_text('corrupt')
        result = self.evaluate(self.second)
        evaluation = self.lab.get(result['evaluation_ids'][0])
        self.assertEqual(evaluation.verdict, 'incomplete')
        self.assertEqual(self.gpu.call_count, 1)

    def test_tools_describe_actual_mechanisms(self):
        for words, expected in ((['evaluate'], 'not an initial pose'), (['structure', 'repack'], 'Backbone coordinates are identical')):
            out = io.StringIO()
            with redirect_stdout(out):
                code = main(['--root', str(self.lab.workspace.root), 'tools', 'show', *words])
            self.assertEqual(code, 0)
            self.assertIn(expected, out.getvalue())


if __name__ == '__main__':
    unittest.main()
