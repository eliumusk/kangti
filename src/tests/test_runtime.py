import os
import fcntl
from pathlib import Path
import signal
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from kernel.process import gpu_lease, run_process, single_writer


class StopTests(unittest.TestCase):
    def test_unlimited_process_completes_and_remains_cancellable(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_process([sys.executable, "-c", "print('finished')"],
                                 tmp, Path(tmp) / "complete", None)
            self.assertEqual(result["status"], "completed")
            cancel = threading.Event()
            timer = threading.Timer(.2, cancel.set)
            timer.start()
            try:
                result = run_process([sys.executable, "-c", "import time; time.sleep(60)"],
                                     tmp, Path(tmp) / "cancel", None, cancel=cancel)
            finally:
                timer.join()
            self.assertEqual(result["status"], "cancelled")

    def test_unlimited_gpu_wait_acquires_released_lock_and_can_cancel(self):
        import socket
        with tempfile.TemporaryDirectory() as tmp, patch("kernel.process.gpu_free_memory", return_value=24000):
            path = Path(tmp) / f"assets/locks/gpu-{socket.gethostname()}-0.lock"
            path.parent.mkdir(parents=True)
            with path.open("a+") as held:
                fcntl.flock(held, fcntl.LOCK_EX)
                timer = threading.Timer(.15, lambda: fcntl.flock(held, fcntl.LOCK_UN))
                timer.start()
                try:
                    with gpu_lease(tmp, [0], None) as gpu:
                        self.assertEqual(gpu, 0)
                        with self.assertRaises(BlockingIOError):
                            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    timer.join()
                fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
                cancel = threading.Event()
                timer = threading.Timer(.15, cancel.set)
                timer.start()
                try:
                    with self.assertRaisesRegex(RuntimeError, "cancelled"):
                        with gpu_lease(tmp, [0], None, cancel=cancel):
                            self.fail("Must not acquire an already held GPU")
                finally:
                    timer.join()

    def test_timeout_stops_descendant_even_after_leader_exits(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = ('import subprocess,sys,time; '
                    'subprocess.Popen([sys.executable,"-c",'
                    '"import signal,time,pathlib; signal.signal(signal.SIGTERM,signal.SIG_IGN); '
                    'time.sleep(2); pathlib.Path(\\\"leaked\\\").write_text(\\\"bad\\\")"]); time.sleep(60)')
            result = run_process([sys.executable, "-c", code], tmp, Path(tmp) / "logs", .5)
            self.assertEqual(result["status"], "timeout")
            time.sleep(2)
            self.assertFalse((Path(tmp) / "leaked").exists())

    def test_cancel_and_nested_process_group_relay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = Path(__file__).resolve().parents[1]
            code = ('from kernel.process import run_process; import sys; '
                    'run_process([sys.executable,"-c",'
                    '"import time,pathlib; time.sleep(2); pathlib.Path(\\\"leaked\\\").write_text(\\\"bad\\\")"],'
                    '".","inner",60)')
            cancel = threading.Event()
            timer = threading.Timer(.5, cancel.set)
            timer.start()
            try:
                result = run_process([sys.executable, "-c", code], root, root / "outer", 60,
                    env=os.environ | {"PYTHONPATH": str(source)}, cancel=cancel)
            finally:
                timer.join()
            self.assertEqual(result["status"], "cancelled")
            self.assertIn('"status": "cancelled"', (root / "inner/process.json").read_text())
            time.sleep(2)
            self.assertFalse((root / "leaked").exists())


class SingleWriterTests(unittest.TestCase):
    def test_a_second_live_call_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "reward-01"
            with single_writer(directory):
                with self.assertRaises(RuntimeError):
                    with single_writer(directory):
                        self.fail("a second call must not enter")
            with single_writer(directory):  # 释放后可以再进来，续跑靠的是这个锁而不是进程身份
                pass
