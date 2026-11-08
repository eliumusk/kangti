"""New CLI/API semantics and real cross-process jobs, without legacy aliases."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from lab import Lab
from lab.api import dispatch
from lab.cli import parser, request_for
from lab.jobs import Jobs
from lab.operations import Operations, ToolFailure
from lab.registry import normalize
from lab.domain import Evaluation
from kernel.utils import now


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.lab = Lab.initialize(Path(self.temp.name) / 'campaign', 'arc-nl', 'arc-nl-vhh-exploration', kind='test')
        self.exp = self.lab.start_experiment('Exercise object-driven actions')
        self.sequence = self.lab.workspace.context()['target']['seed_binder_sequence']
        self.batch = self.lab.register_batch(self.exp.id, 'imported', [
            {'sequence': self.sequence, 'structure_file': 'inputs/seed-complex.pdb'}],
            source={'url': 'https://www.rcsb.org/structure/8QF4'})
        self.candidate, self.structure = self.lab.resolve([self.batch.id])[0]

    def test_same_catalog_drives_cli_and_validates_method_parameters(self):
        args = parser().parse_args(['generate', '--method', 'mpnn', '--experiment', self.exp.id,
                                   '--count', '2', '--source', self.structure.id])
        req = request_for(args)['payload']['request']
        self.assertEqual(req['operation'], 'generate.mpnn')
        self.assertEqual(normalize(req)['parameters']['count'], 2)
        with self.assertRaisesRegex(ValueError, 'Unsupported'):
            request_for(parser().parse_args(['generate', '--method', 'mpnn', '--experiment', self.exp.id,
                                            '--num-designs', '2']))
        with self.assertRaisesRegex(ValueError, 'Unsupported'):
            normalize({'operation': 'evaluate.v4', 'parameters': {'threshold': 0}})
        with self.assertRaises(SystemExit), patch('sys.stderr', io.StringIO()):
            parser().parse_args(['evaluation', 'complete', '--verdict', 'pass'])

    def test_prepare_requires_a_raw_file_instead_of_registered_ids(self):
        with self.assertRaisesRegex(ValueError,'requires --file'):
            normalize({'operation':'structure.prepare','refs':[self.structure.id]})
        with self.assertRaisesRegex(ValueError,'requires --file'):
            normalize({'operation':'structure.prepare'})
        self.assertEqual(normalize({'operation':'structure.prepare','file':'scratch/input.pdb'})['file'],
                         'scratch/input.pdb')

    def test_empty_generation_and_engineering_error_are_different(self):
        ops = Operations(self.lab)
        request = {'operation': 'generate.bindcraft2', 'experiment': self.exp.id}
        with patch.object(ops, '_call', return_value=({'designs': [], 'rejected': []}, {'tool': 'bindcraft2'})):
            result = ops.run(request)
        self.assertEqual((result['execution'], result['production']), ('succeeded', 'empty'))
        self.assertEqual(self.lab.get(result['data']['candidate_set_id']).items, [])
        with patch.object(ops, '_call', side_effect=ToolFailure('GPU error', stage='bindcraft2')):
            with self.assertRaises(ToolFailure):
                ops.run(request)

    def test_generation_registers_objects_without_agent_json_or_paths(self):
        ops = Operations(self.lab)
        with patch.object(ops, '_call', return_value=({'designs': [
            {'sequence': self.sequence, 'structure_file': 'inputs/seed-complex.pdb', 'metrics': {'native': .8}}]},
            {'tool': 'boltzgen'})):
            result = ops.run({'operation': 'generate.boltzgen', 'experiment': self.exp.id})
        batch = self.lab.get(result['data']['candidate_set_id'])
        self.assertEqual(batch.items[0]['candidate_id'], self.candidate.id)
        self.assertTrue(batch.items[0]['structure_id'])
        self.assertEqual(batch.items[0]['metrics']['native'], .8)
        self.assertEqual(len(self.lab.list('candidate')), 1)

    def test_formal_fail_is_successful_execution_and_is_reused(self):
        ops = Operations(self.lab)
        report = {'candidates': [{'id': self.candidate.id, 'status': 'fail',
                                 'failed_rules': ['ipsae'], 'checks': {'ipsae': {'value': .1}}}]}
        request = {'operation': 'evaluate.v4', 'experiment': self.exp.id, 'refs': [self.batch.id]}
        with patch.object(ops, '_call', return_value=(report, {'tool': 'reward'})) as call:
            first = ops.run(request)
            second = ops.run(request)
        self.assertEqual(call.call_count, 1)
        self.assertEqual(first['execution'], 'succeeded')
        evaluation_id = first['data']['evaluation_ids'][0]
        self.assertEqual(self.lab.get(evaluation_id).verdict, 'fail')
        self.assertEqual(second['data']['evaluation_ids'], [evaluation_id])

    def test_api_rejects_manual_verdict_arbitrary_process_and_path_escape(self):
        for command in [
            {'action': 'evaluation.complete', 'payload': {'verdict': 'pass'}},
            {'action': 'submit', 'payload': {'request': {'operation': 'process', 'argv': ['bash']}}},
            {'action': 'import', 'payload': {'kind': 'structure', 'file': '/etc/passwd',
                                             'experiment': self.exp.id, 'source': {'description': 'test'}}},
        ]:
            with self.subTest(command=command), self.assertRaises(ValueError):
                dispatch(self.lab, command)

    def test_show_filters_failures_without_an_analysis_script(self):
        ev = Evaluation(id='eval-test', created_at=now(), candidate_id=self.candidate.id,
                        structure_id=self.structure.id, experiment_id=self.exp.id,
                        contract_sha256=self.lab.campaign.contract_sha256, verdict='fail',
                        checks={'ipsae': {'value': .2}}, failed_rules=['ipsae'], source={'tool': 'fixture'})
        self.lab.store.put(ev)
        result = dispatch(self.lab, {'action': 'show', 'payload': {'kind': 'evaluation', 'verdict': 'fail',
                                                                 'failed_rule': 'ipsae', 'failed_count': 1,
                                                                 'sort_by': 'checks.ipsae.value'}})
        self.assertEqual([r['id'] for r in result], ['eval-test'])

    def test_job_survives_submitter_and_idempotency_is_atomic(self):
        request = {'operation': 'inspect.input', 'refs': [self.batch.id]}
        jobs = Jobs(self.lab)
        with ThreadPoolExecutor(max_workers=4) as pool:
            all_jobs = list(pool.map(lambda _: jobs.submit(request, key='one-request', launch=False), range(4)))
        self.assertEqual(len({j.id for j in all_jobs}), 1)
        job = all_jobs[0]
        # A fresh service object starts and waits for the persisted request.
        recovered = Jobs(Lab.open(self.lab.workspace.root))
        recovered.recover()
        finished = recovered.wait(job.id, timeout=15)
        self.assertEqual(finished.execution, 'succeeded', finished.error)
        self.assertEqual(finished.result['items'][0]['candidate_id'], self.candidate.id)
        self.assertEqual(jobs.submit(request, key='one-request').id, job.id)
        with self.assertRaisesRegex(ValueError, 'different request'):
            jobs.submit({'operation': 'inspect.input', 'refs': []}, key='one-request')

    def test_recover_many_terminal_jobs_replays_journal_once(self):
        jobs = Jobs(self.lab)
        for i in range(24):
            job = jobs.submit({'operation':'inspect.input','refs':[self.batch.id]}, key=f'recover-{i}', launch=False)
            jobs.cancel(job.id)
        with patch.object(self.lab.store, 'read', wraps=self.lab.store.read) as read:
            recovered = jobs.recover()
        self.assertEqual(len(recovered), 24)
        self.assertEqual(read.call_count, 1)

    def test_queued_cancel_and_lost_worker_are_not_scientific_failures(self):
        jobs = Jobs(self.lab)
        job = jobs.submit({'operation': 'inspect.input', 'refs': [self.batch.id]}, launch=False)
        cancelled = jobs.cancel(job.id)
        self.assertEqual(cancelled.execution, 'cancelled')
        retry = jobs.submit(job.request, new_attempt=True, launch=False)
        import socket
        jobs.update(retry.id, execution='running', pid=99999999, process_identity='missing', host=socket.gethostname())
        lost = jobs.get(retry.id)
        self.assertEqual(lost.execution, 'interrupted')
        self.assertEqual(lost.error['kind'], 'worker_lost')
        self.assertEqual(self.lab.list('evaluation'), [])

    def test_cancel_after_partial_results_preserves_object_ids(self):
        from lab.jobs import execute
        import os
        jobs = Jobs(self.lab)
        job = jobs.submit({'operation': 'generate.bindcraft2', 'experiment': self.exp.id}, launch=False)
        def interrupted(operation_service, request, job_id):
            operation_service.lab.register_batch(self.exp.id, 'bindcraft2', [],
                                                source={'tool': 'fixture'}, job_id=job_id)
            Path(os.environ['KANGTI_JOB_CANCEL_FILE']).touch()
            raise InterruptedError('cancel after valid partial output')
        with patch.dict(os.environ), patch.object(Operations, 'run', interrupted):
            execute(self.lab.workspace.root, job.id)
        result = jobs.get(job.id)
        self.assertEqual(result.execution, 'cancelled')
        self.assertEqual(result.production, 'partial')
        self.assertEqual(len(result.result['partial_object_ids']), 1)
        self.assertEqual(self.lab.get(result.result['partial_object_ids'][0]).job_id, job.id)

    def test_batch_evaluation_amortizes_distinct_sequences_and_keeps_poses_separate(self):
        other_sequence = ('A' if self.sequence[0] != 'A' else 'V') + self.sequence[1:]
        from lab.domain import Candidate, Structure
        from kernel.utils import digest
        other = Candidate(id='cand-other', created_at=now(), sequence=other_sequence, sequence_sha256=digest(other_sequence))
        # The runner is mocked; these records test panel selection, not molecular validity.
        structure = replace(self.structure, id='struct-other', candidate_id=other.id,
                            chains={'A': self.structure.chains['A'], 'B': other_sequence})
        self.lab.store.put(other, structure)
        ops = Operations(self.lab)
        def measure(name, params):
            from kernel.utils import read_json
            rows = read_json(self.lab.workspace.path(params['candidates']))
            return {'candidates': [{'id': row['id'], 'status': 'fail', 'checks': {}, 'failed_rules': []} for row in rows]}, {'tool': 'reward'}
        with patch.object(ops, '_call', side_effect=measure) as call:
            result = ops.run({'operation':'evaluate.v4','experiment':self.exp.id,'refs':[self.structure.id,structure.id]})
        self.assertEqual(call.call_count, 1)
        self.assertEqual(result['data']['count'], 2)

    def test_method_arguments_cannot_inject_commands(self):
        from lab.tools.rfantibody import _settings
        with self.assertRaisesRegex(ValueError, 'numeric lengths'):
            _settings({'loops': "H1:7'; touch /tmp/injected; '"})

    def test_independent_reward_panels_run_concurrently(self):
        from lab.domain import Candidate, Structure
        from kernel.utils import digest, read_json
        import threading
        refs = [self.structure.id]
        for i, aa in enumerate('ACDEFG'):
            sequence = aa + self.sequence[1:]
            candidate = Candidate(id=f'cand-parallel-{i}', created_at=now(), sequence=sequence,
                                  sequence_sha256=digest(sequence))
            structure = replace(self.structure, id=f'struct-parallel-{i}', candidate_id=candidate.id,
                                chains={'A':self.structure.chains['A'],'B':sequence})
            self.lab.store.put(candidate, structure)
            refs.append(structure.id)
        barrier = threading.Barrier(2)
        def measure(name, params):
            rows = read_json(self.lab.workspace.path(params['candidates']))
            barrier.wait(timeout=5)
            return {'candidates':[{'id':r['id'],'status':'fail','checks':{},'failed_rules':[]} for r in rows]}, {'tool':'reward'}
        ops = Operations(self.lab)
        with patch.object(ops, '_call', side_effect=measure) as call:
            result = ops.run({'operation':'evaluate.v4','experiment':self.exp.id,'refs':refs})
        self.assertEqual(call.call_count, 2)
        self.assertEqual(result['data']['count'], 7)


if __name__ == '__main__':
    unittest.main()
