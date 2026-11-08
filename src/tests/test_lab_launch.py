"""V4 launcher freezes task inputs and separates agent from executor permissions."""
from pathlib import Path
import tempfile
import unittest
import json
from unittest.mock import patch
from lab.launch import parser, prepare_campaign, build_prompt, container_command, harness_command
from lab.harness import dsh_model_patch
from kernel.config import load_config, ROOT
from kernel.utils import file_hash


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

    def test_dsh_skill_snapshot_is_hashed_and_mounted_readonly(self):
        home = Path(self.tmp.name)/'home'
        profile = home/'.dsh/profiles/kangti-dsh'
        profile.mkdir(parents=True)
        for name, text in [('package.json','{}'),('cordis.yml','[]'),('cordis.patch.yml','[]')]:
            (profile/name).write_text(text)
        executable = home/'node/bin/dsh'
        executable.parent.mkdir(parents=True)
        executable.write_text('')
        session = self.root/'launches/test'
        session.mkdir(parents=True)
        self.args.model = 'qwen3.8-flash'
        with patch('lab.launch.Path.home',return_value=home), patch('lab.launch.shutil.which',return_value=str(executable)):
            argv, mounts, env = harness_command(self.lab,session,self.args)
        skills = session/'dsh-home/skills'
        hashes = json.loads((session/'skills.json').read_text())['files']
        self.assertEqual(len(hashes),2)
        for path, digest in hashes.items():
            self.assertEqual(file_hash(skills/path),digest)
            self.assertEqual(digest,file_hash(ROOT/'docs/prompts/skills'/path))
        self.assertIn((skills,skills,False),mounts)
        config = json.loads((session/'dsh-model.json').read_text())[-1]['config']
        self.assertFalse(config['includeDefaultRoots'])
        self.assertEqual(config['customSkillDirs'],[str(skills)])
