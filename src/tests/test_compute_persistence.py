"""Controller restart keeps queued work, active leases and cancellation."""
from pathlib import Path
import tempfile
import unittest
from compute.controller import Controller, ComputeError


class PersistenceTests(unittest.TestCase):
    def test_queued_request_cancel_survives_dead_submitter_and_restart(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            marker = root / 'cancel'
            controller = Controller(root / 'events.jsonl')
            controller.register({'worker_id': 'w1', 'host': 'host', 'gpu_index': 0,
                                 'gpu_uuid': 'gpu-1', 'capabilities': ['process'], 'free_mb': 24000})
            controller.submit({'id': 'job-orphan', 'environment': {'KANGTI_JOB_CANCEL_FILE': str(marker)}})
            controller.submit({'id': 'job-next'})
            marker.touch()  # Sender is gone: no client cancel request follows.
            restored = Controller(root / 'events.jsonl')
            self.assertEqual(restored.lease('w1')['id'], 'job-next')
            cancelled = restored.job('job-orphan')
            self.assertEqual(cancelled['status'], 'cancelled')
            self.assertIsNone(cancelled['lease_id'])
            self.assertTrue(cancelled['cancel_requested'])
            again = Controller(root / 'events.jsonl')
            self.assertEqual(again.job('job-orphan')['status'], 'cancelled')

    def test_worker_observes_shared_cancellation_after_supervisor_loss(self):
        import threading
        import time
        from unittest.mock import patch
        from compute.worker import GpuWorker
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cancellation = root / 'cancel'
            cancellation.touch()
            worker = object.__new__(GpuWorker)
            worker.active_lock = threading.Lock()
            worker.query_gpu = 0
            active = {'job': {'request': {'log_dir': str(root / 'logs'),
                                         'environment': {'KANGTI_JOB_CANCEL_FILE': str(cancellation)}}},
                      'cancel': threading.Event(), 'monitor_stop': threading.Event()}
            worker.active = active
            with patch('compute.worker.gpu_info', return_value={}):
                thread = threading.Thread(target=worker._monitor, args=('job-orphan',))
                thread.start()
                try:
                    self.assertTrue(active['cancel'].wait(3))
                finally:
                    active['monitor_stop'].set()
                    thread.join(timeout=3)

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
