"""V4 launcher freezes task inputs and separates agent from executor permissions."""
from pathlib import Path
import tempfile
import unittest
from lab.launch import parser, prepare_campaign, build_prompt, container_command
from lab.harness import dsh_model_patch
from settings import load_config, ROOT


class LaunchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'campaign'
        self.args = parser().parse_args(['--root', str(self.root), '--target', 'arc-nl', '--site',
                                         'arc-nl-vhh-exploration', '--kind', 'test', '--init-only'])
        self.lab = prepare_campaign(self.args)

    def test_only_new_v4_campaign_and_frozen_inputs(self):
        self.assertEqual(self.lab.workspace.context()['contract']['ruleset'], 'v4')
        self.assertTrue((self.root / '.bin/lab').is_file())
        self.assertTrue((self.root / 'inputs/target.pdb').is_file())
        self.assertEqual(prepare_campaign(self.args).campaign.id, self.lab.campaign.id)
        self.args.kind = 'experiment'
        with self.assertRaises(ValueError):
            prepare_campaign(self.args)

    def test_container_mounts_formal_state_readonly_without_worker_secrets(self):
        session = self.root / 'launches/test'
        session.mkdir(parents=True)
        token = session / 'token'
        token.write_text('x' * 64)
        command, name = container_command(self.lab, session, 'http://host.docker.internal:1234', token,
                                          ['/usr/bin/python3', '-m', 'lab', 'show', 'summary'])
        self.assertIn('--read-only', command)
        self.assertIn(f'type=bind,src={self.root},dst={self.root},readonly', command)
        self.assertIn(f'type=bind,src={self.root / "scratch"},dst={self.root / "scratch"}', command)
        self.assertFalse(any('docker.sock' in arg or 'KANGTI_COMPUTE_TOKEN' in arg for arg in command))
        self.assertNotIn('--privileged', command)

    def test_dsh_model_selection_preserves_catalog(self):
        patch = dsh_model_patch(load_config()['runtime'], 'glm-5.3')
        self.assertEqual(patch[-1]['config']['model'], 'glm-5.3')
        with self.assertRaises(ValueError):
            dsh_model_patch(load_config()['runtime'], 'missing')
