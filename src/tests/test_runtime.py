import os
from pathlib import Path
import signal
import sys
import tempfile
import threading
import time
import unittest

from runtime import run_process


class StopTests(unittest.TestCase):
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
            code = ('from runtime import run_process; import sys; '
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
