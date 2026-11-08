"""The public CLI accepts object IDs and rejects removed control surfaces."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from lab import Lab
from lab.cli import main


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'campaign'
        self.lab = Lab.initialize(self.root, 'arc-nl', 'arc-nl-vhh-exploration', kind='test')

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(['--root', str(self.root), *args])
        self.assertEqual(code, 0, err.getvalue())
        return json.loads(out.getvalue())['result']

    def test_import_inspect_and_read_without_writing_json(self):
        exp = self.cli('experiment', 'start', '--hypothesis', 'known public starting point')
        batch = self.cli('import', '--kind', 'structure', '--experiment', exp['id'],
                         '--file', 'inputs/seed-complex.pdb', '--url', 'https://www.rcsb.org/structure/8QF4')
        job = self.cli('inspect', '--input', batch['id'], '--wait', '15')
        self.assertEqual(job['execution'], 'succeeded')
        self.assertTrue(job['result']['items'][0]['structure_valid'])
        candidates = self.cli('show', 'candidate')
        self.assertEqual(len(candidates), 1)
        self.assertNotIn('structure_file', candidates[0])
        self.assertEqual(len(self.cli('show', 'structure')), 2)

    def test_tools_need_no_campaign_and_show_parameters(self):
        info = self.cli('tools', 'show', 'generate.mpnn')
        self.assertEqual(info['parameters']['count']['maximum'], 64)
        self.assertIn('sequence-only', info['outputs'])

    def test_default_catalog_hides_bindcraft_but_explicit_access_remains(self):
        self.assertNotIn('generate.bindcraft2', [r['name'] for r in self.cli('tools', 'list')])
        self.assertIn('generate.bindcraft2', [r['name'] for r in self.cli('tools', 'list', '--all')])
        self.assertFalse(self.cli('tools', 'show', 'generate.bindcraft2')['default_visible'])

    def test_results_filters_joined_facts_without_json_glue(self):
        rows = self.cli('show', 'results', self.lab.seed()['candidate_id'], '--limit', '1')['rows']
        self.assertEqual(rows[0]['structure_id'], self.lab.seed()['structure_id'])
        self.assertTrue(rows[0]['ready_for_evaluation'])

    def test_journal_is_discoverable_and_readable_in_every_output_format(self):
        experiment = self.lab.start_experiment('A research question')
        note = self.lab.note(experiment.id, 'A research observation')
        self.lab.close_experiment(experiment.id, 'A tentative conclusion')
        summary = self.cli('show', 'summary')
        self.assertEqual(summary['journal_command'], f'lab show journal {self.lab.campaign.id}')
        self.assertNotIn('A research observation', json.dumps(summary))
        for fmt in ('json', 'compact', 'brief', 'table'):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = main(['--root', str(self.root), 'show', 'journal', self.lab.campaign.id,
                             '--offset', '1', '--limit', '1', '--format', fmt])
            self.assertEqual(code, 0, err.getvalue())
            self.assertIn(note.id, out.getvalue())
            self.assertIn('A research observation', out.getvalue())
            self.assertNotIn('A tentative conclusion', out.getvalue())
            self.assertIn('UNVERIFIED', out.getvalue())
