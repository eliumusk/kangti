"""Paired reports use a real journal cutoff and do not re-award known inputs."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from dataclasses import replace

from lab import Lab
from lab.domain import Evaluation
from kernel.utils import now, write_json

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('discovery_pilot', ROOT / 'scripts/discovery_pilot.py')
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)


class PilotTests(unittest.TestCase):
    def test_drain_cancels_compute_requests_even_if_lab_already_ended(self):
        from compute.controller import Controller
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'events.jsonl'
            controller = Controller(path)
            controller.submit({'id': 'job-orphan'})
            class Client:
                def call(self, route, payload):
                    self.assert_route = route
                    return controller.cancel(payload['id'])
                def status(self):
                    return controller.status()
            value = pilot.drain_pool(Client(), path.with_suffix('.state.json'), timeout=1)
            self.assertEqual(value['requested'], ['job-orphan'])
            self.assertEqual(value['still_active'], [])
            self.assertEqual(controller.job('job-orphan')['status'], 'cancelled')

    def test_boundary_excludes_future_passes_and_seed_is_not_new(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / 'pair-01/standard'
            lab = Lab.initialize(directory / 'campaign', 'arc-nl', 'arc-nl-vhh-exploration', kind='test')
            exp = lab.start_experiment('Accounting boundary')
            seed = lab.get(lab.seed()['structure_id'])
            seq = lab.get(seed.candidate_id).sequence
            batch = lab.register_batch(exp.id, 'mpnn', [{'sequence': 'A' + seq[1:]}], source={'tool': 'sample'})
            cid = batch.items[0]['candidate_id']
            structure = replace(seed, id='struct-variant', candidate_id=cid,
                                chains=seed.chains | {'B': 'A' + seq[1:]}, created_at=now())
            lab.store.put(structure)
            started = now()
            first = Evaluation(id='eval-seed', created_at=now(), candidate_id=seed.candidate_id,
                structure_id=seed.id, experiment_id=exp.id, contract_sha256=lab.campaign.contract_sha256,
                verdict='pass', checks={}, failed_rules=[], source={})
            lab.store.put(first)
            cutoff = now()
            lab.store.put(replace(first, id='eval-future', created_at=now(), candidate_id=cid, structure_id=structure.id))
            write_json(directory / 'session.json', {'status': 'completed', 'pair': 1, 'arm': 'standard',
                'created_at': started, 'started_at': started, 'launch_started_at': started, 'agent_exited_at': cutoff})
            write_json(directory / 'infrastructure/controller/events.state.json', {'jobs': {
                'job-orphan': {'id': 'job-orphan', 'status': 'queued', 'submitted_at': started,
                               'started_at': None, 'finished_at': None}}})
            before = lab.workspace.journal_path.read_bytes()
            value = pilot.report_arm(directory, {'seconds': 1800, 'created_at': started})
            self.assertEqual(value['new_pass_sequences'], 0)
            self.assertEqual(value['new_evaluated_sequences'], 0)
            self.assertEqual(value['new_pass_details'], [])
            self.assertEqual(value['compute']['requests'], 1)
            self.assertEqual(value['compute']['leased_requests'], 0)
            self.assertEqual(value['compute']['active_at_shutdown'], ['job-orphan'])
            self.assertGreaterEqual(value['compute']['queue_seconds'], 0)
            self.assertEqual(before, lab.workspace.journal_path.read_bytes())
            state = lab.store.read_at(pilot.boundary_at(lab.workspace.root, cutoff))
            self.assertIn('eval-seed', state)
            self.assertNotIn('eval-future', state)


if __name__ == '__main__':
    unittest.main()
