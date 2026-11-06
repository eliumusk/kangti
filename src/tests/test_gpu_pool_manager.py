"""Remote worker launch keeps Docker options ahead of the image and command."""
import argparse
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import gpu_pool
from scripts.gpu_pool_fleet import cuda_probe


class WorkerLaunchTests(unittest.TestCase):
    def test_resident_environment_precedes_image_and_worker_argv(self):
        calls = []
        def remote(ip, argv, timeout=30):
            calls.append(argv)
            if argv[0] == "nvidia-smi":
                return type("Result", (), {"returncode": 0, "stdout": "GPU-test\n", "stderr": ""})()
            return type("Result", (), {"returncode": 0, "stdout": "container-id\n", "stderr": ""})()

        with tempfile.TemporaryDirectory() as raw:
            token = Path(raw) / "token"
            token.write_text("test-token")
            args = argparse.Namespace(host="GPU-node006-2404", gpu=6,
                                      endpoint="http://controller", token_file=token,
                                      workers_dir=Path(raw) / "workers", run_name="test",
                                      capability=[], resident="esmfold2", share_group=None,
                                      instance=None)
            with patch.object(gpu_pool, "remote", side_effect=remote):
                gpu_pool.start_worker(args)
        command = calls[-1]
        image_index = command.index(gpu_pool.COMPUTE_IMAGE)
        for option in ("USER=kangti", "LOGNAME=kangti", "LD_LIBRARY_PATH"):
            self.assertTrue(any(value.startswith(option) for value in command[:image_index]), option)
        self.assertLess(command.index("--entrypoint"), image_index)
        self.assertEqual(command[image_index + 1], "-m")
        self.assertEqual(command[image_index + 2], "compute.worker")

    def test_remote_cuda_probe_uses_the_worker_image(self):
        result = type("Result", (), {"returncode": 0, "stdout": "", "stderr": ""})()
        with patch("scripts.gpu_pool_fleet.socket.gethostname", return_value="another-host"), \
             patch("scripts.gpu_pool_fleet.remote", return_value=result) as remote:
            self.assertEqual(cuda_probe({"name": "node-a", "ip": "192.0.2.1"}, 7), 0)
        self.assertIn(gpu_pool.COMPUTE_IMAGE, remote.call_args.args[1])


if __name__ == "__main__":
    unittest.main()
