"""Controller restart keeps queued work, active leases and cancellation."""
from pathlib import Path
import tempfile
import unittest
from compute.controller import Controller, ComputeError


class PersistenceTests(unittest.TestCase):
    def test_restart_retains_active_lease_and_accepts_worker_completion(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'events.jsonl'
            first = Controller(path)
            first.register({'worker_id':'w1','host':'host','gpu_index':0,'gpu_uuid':'gpu-1',
                            'capabilities':['process'],'free_mb':24000})
            queued = first.submit({'id':'job-one','requires':['process']})
            running = first.lease('w1')
            first.submit({'id':'job-two','requires':['process']})
            first.cancel('job-one')
            restored = Controller(path)
            self.assertEqual(restored.job('job-one')['lease_id'], running['lease_id'])
            self.assertTrue(restored.heartbeat('w1')['cancel'])
            with self.assertRaisesRegex(ComputeError,'busy worker'):
                restored.lease('w1')
            restored.complete('w1','job-one',running['lease_id'],{'status':'cancelled'})
            self.assertEqual(restored.lease('w1')['id'],'job-two')
            again = Controller(path)
            self.assertEqual(again.job('job-one')['status'],'cancelled')
            self.assertEqual(again.job('job-two')['status'],'running')
