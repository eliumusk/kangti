"""Contract tests for the Germinal adapter; GPU runs are smoke-tested."""
import tempfile
import unittest
import os
import signal
import subprocess
from pathlib import Path
from unittest.mock import patch

from lab import Lab
from lab.tools.base import ToolContext, ToolRequest
from lab.tools.germinal import GerminalTool, _build_config_dir, _hotspot_residue, _settings
from lab.tools.germinal_runtime import check_packages, check_native
from lab.jobs import Jobs, execute

ROOT = Path(__file__).resolve().parents[2]


class GerminalContractTests(unittest.TestCase):
    def test_defaults_are_explicit(self):
        self.assertEqual(_settings({}), {"max_trajectories": 8,
                                         "max_passing_designs": 2})

    def test_payload_is_narrow(self):
        with self.assertRaisesRegex(ValueError, "unknown generate fields"):
            _settings({"structure_model": "af3"})
        with self.assertRaisesRegex(ValueError, "between 1 and 64"):
            _settings({"max_trajectories": 0})
        with self.assertRaisesRegex(ValueError, "between 1 and 16"):
            _settings({"max_passing_designs": 0})

    def test_hotspot_residue_resolves_letter_and_number(self):
        residue = _hotspot_residue(ROOT / "targets/cfl1/target.pdb", 133)
        self.assertRegex(residue, r"^[A-Z]\d+$")

    def test_build_config_dir_generates_target_and_pins_chai(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "campaign"
            lab = Lab.initialize(root, "arc-nl", "arc-nl-vhh-exploration")
            context = ToolContext(workspace=lab.workspace, campaign=lab.campaign)
            work = Path(temporary) / "work"
            work.mkdir()
            spec = {
                "hotspots": [16, 13, 35],
                "chain_sequences": {"A": "ACDE"},
            }
            _build_config_dir(work, context, spec,
                              ROOT / "targets/arc-nl/target.pdb", "exp_test")
            config = (work / "configs" / "config.yaml").read_text(encoding="utf-8")
            self.assertIn("target: arc-nl", config)
            target = (work / "configs" / "target" / "arc-nl.yaml").read_text(encoding="utf-8")
            self.assertIn("target_hotspots: \"A16,A13,A35\"", target)
            self.assertIn("hotspot_residue:", target)
            run = (work / "configs" / "run" / "vhh_pdl1.yaml").read_text(encoding="utf-8")
            self.assertIn('structure_model: "chai"', run)
            self.assertNotIn('structure_model: "protenix"', run)
            filters = list((work / "configs" / "filter").rglob("*.yaml"))
            self.assertTrue(filters, "filter configs must be copied")
            self.assertFalse((work / 'pdbs').is_symlink())
            self.assertEqual([p.name for p in (work / 'pdbs').iterdir()], ['nb.pdb'])
            generated = work / 'pdbs' / 'target-specific-start.pdb'
            generated.write_text('private generated complex')
            self.assertFalse((ROOT / 'assets/sources/germinal/pdbs' / generated.name).exists())

    def test_package_drift_is_detected_before_gpu_work(self):
        with patch('lab.tools.germinal_runtime.importlib.metadata.version', return_value='2.11.0'):
            with self.assertRaisesRegex(RuntimeError, 'torch: expected 2.6.0\\+cu124'):
                check_packages()

    def test_mixed_cuda_wheels_are_rejected_even_when_cu12_metadata_matches(self):
        from kernel.utils import read_json
        pins = read_json(ROOT / 'assets/manifests/germinal.json')['runtime_packages']
        pins.update(line.split('==',1) for line in (ROOT/'assets/manifests/germinal-runtime.txt').read_text().splitlines()
                    if line.strip() and not line.startswith('#'))
        mixed = type('Distribution', (), {'metadata':{'Name':'nvidia-cudnn-cu13'}})()
        with patch('lab.tools.germinal_runtime.importlib.metadata.version',side_effect=pins.__getitem__), patch('lab.tools.germinal_runtime.importlib.metadata.distributions',return_value=[mixed]):
            with self.assertRaisesRegex(RuntimeError, 'CUDA 13 packages'):
                check_packages()

    def test_missing_native_library_fails_before_design(self):
        result = subprocess.CompletedProcess([], 0, 'libgfortran.so.5 => not found\n', '')
        with patch('lab.tools.germinal_runtime.subprocess.run',return_value=result):
            with self.assertRaisesRegex(RuntimeError, 'DAlphaBall.*libgfortran'):
                check_native()

    def test_environment_failure_survives_adapter_and_job_without_retry(self):
        with tempfile.TemporaryDirectory() as temporary, patch.dict(os.environ):
            lab = Lab.initialize(Path(temporary) / 'campaign', 'arc-nl', 'arc-nl-vhh-exploration')
            experiment = lab.start_experiment('runtime regression')
            jobs = Jobs(lab)
            job = jobs.submit({'operation':'generate.germinal','experiment':experiment.id}, launch=False)
            failed = subprocess.CompletedProcess([], 78, '', '[kangti] environment check failed: dependency drift')
            handlers = {s:signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT)}
            try:
                with patch('lab.tools.germinal.subprocess.run', return_value=failed), patch('lab.tools.germinal.step.run') as step:
                    execute(str(lab.workspace.root), job.id)
                step.assert_not_called()
            finally:
                for s, handler in handlers.items():signal.signal(s, handler)
            result = jobs.get(job.id)
            self.assertEqual(result.execution, 'failed')
            self.assertEqual(result.error['kind'], 'environment_error')
            self.assertFalse(result.error['retryable'])
            self.assertIn('dependency drift', result.error['message'])

    def test_gpu_preflight_failure_is_not_a_scientific_empty_result(self):
        with tempfile.TemporaryDirectory() as temporary:
            lab = Lab.initialize(Path(temporary) / 'campaign', 'arc-nl', 'arc-nl-vhh-exploration')
            def failed_gpu(root, directory, argv, **kwargs):
                (directory / 'logs').mkdir(parents=True)
                (directory / 'logs/stderr.log').write_text('[kangti] environment check failed: CUDA unavailable\n')
                return {'status':'failed','process':{'returncode':78}}, directory
            with patch('lab.tools.germinal.subprocess.run', return_value=subprocess.CompletedProcess([],0)), patch('lab.tools.germinal.step.run', side_effect=failed_gpu):
                result = GerminalTool().run(ToolRequest('generate', {}), ToolContext(lab.workspace,lab.campaign))
            self.assertEqual(result.error_kind, 'environment_error')
            self.assertFalse(result.retryable)
            self.assertIn('CUDA unavailable', result.outputs['error'])


if __name__ == "__main__":
    unittest.main()
