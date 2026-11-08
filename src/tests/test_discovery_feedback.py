"""Feedback distinguishes old results from new observations without redefining V4."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from lab import Lab
from lab.api import dispatch
from lab.catalogue import cdr_profile
from lab.discovery import Discovery, brief, edit_distance
from lab.domain import Evaluation
from lab.history import configure, install_scope
from lab.jobs import Jobs
from lab.launch import parser, prepare_campaign, build_prompt
from kernel.utils import now, write_json


def annotation(sequence):
    # A synthetic but complete IMGT assignment with all three CDRs.
    labels = [*range(1, 27), *range(27, 39), *range(39, 56), *range(56, 66),
              *range(66, 105), *range(105, 118), *range(118, 200)]
    return {'raw': {'numbering': [[[p, ' '], aa] for p, aa in zip(labels, sequence)],
                    'chain_type': 'H', 'scheme': 'imgt', 'error': None}}


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.lab = Lab.initialize(Path(self.temp.name) / 'lab', 'arc-nl', 'arc-nl-vhh-exploration', kind='test')
        self.exp = self.lab.start_experiment('feedback fixture')
        self.seed = self.lab.get(self.lab.seed()['structure_id'])
        self.sequence = self.lab.get(self.seed.candidate_id).sequence
        write_json(self.lab.workspace.root / 'inputs/feedback.json', {'mode': 'discovery'})
        self.evaluate('eval-seed', self.seed.candidate_id, self.seed.id)

    def evaluate(self, eid, cid, sid, verdict='pass', numbered=True, job_id=None):
        output = 'artifacts/evaluation/' + eid
        if numbered:
            write_json(self.lab.workspace.path(output) / 'candidates' / cid / 'numbering.json',
                       annotation(self.lab.get(cid).sequence))
        ev = Evaluation(id=eid, created_at=now(), candidate_id=cid, structure_id=sid,
                        experiment_id=self.exp.id, contract_sha256=self.lab.campaign.contract_sha256,
                        verdict=verdict, failed_rules=[], checks={}, job_id=job_id,
                        source={'outputs': {'output': output}})
        self.lab.store.put(ev)
        return ev

    def variant(self, position=108):
        seq = list(self.sequence)
        seq[position] = 'A' if seq[position] != 'A' else 'G'
        batch = self.lab.register_batch(self.exp.id, 'mpnn', [{'sequence': ''.join(seq),
            'parent_ids': [self.seed.candidate_id]}], source={'tool': 'sample'})
        cid = batch.items[0]['candidate_id']
        # Mock structural coordinates only; these tests do not execute scientific inference.
        struct = replace(self.seed, id='struct-' + cid, candidate_id=cid,
                         chains=self.seed.chains | {'B': ''.join(seq)}, created_at=now())
        self.lab.store.put(struct)
        return cid, struct.id

    def test_complete_numbering_required_and_insertions_count_as_edits(self):
        self.assertEqual(edit_distance('ABCDE', 'BCDEA'), 2)
        self.assertEqual(edit_distance('AAA', 'AAAA'), 1)
        raw = annotation(self.sequence)
        self.assertEqual(len(cdr_profile(self.sequence, raw)), 3)
        raw['raw']['numbering'].pop()
        with self.assertRaises(ValueError):
            cdr_profile(self.sequence, raw)

    def test_batch_cannot_count_its_other_members_as_previous_passes(self):
        a, sa = self.variant(108)
        b, sb = self.variant(109)
        cutoff = now()
        evs = [self.evaluate('eval-a', a, sa), self.evaluate('eval-b', b, sb)]
        value = Discovery(self.lab).batch([a, b, a], cutoff, evs)
        self.assertEqual(value['unique_sequences'], 2)
        self.assertEqual(value['new_sequence_passes'], 2)
        self.assertEqual(value['newly_passing_sequences'], 2)
        for ex in value['examples']:
            self.assertEqual(ex['nearest']['candidate_id'], self.seed.candidate_id)
            self.assertEqual(ex['nearest']['total_cdr_edits'], 1)
        reused = Discovery(self.lab).batch([a, b], now(), evs)
        self.assertEqual(reused['newly_passing_sequences'], 0)

    def test_framework_change_is_not_a_new_cdr_and_missing_numbering_stays_unknown(self):
        a, sa = self.variant(0)
        b, sb = self.variant(3)
        cutoff = now()
        evs = [self.evaluate('eval-a', a, sa), self.evaluate('eval-b', b, sb, numbered=False)]
        value = Discovery(self.lab).batch([a, b], cutoff, evs)
        self.assertEqual(value['identical_cdrs_to_prior_pass'], 1)
        self.assertEqual(value['numbering_unavailable'], 1)

    def test_job_delivery_and_full_json_share_facts_without_new_execution(self):
        a, sa = self.variant()
        jobs = Jobs(self.lab)
        job = jobs.submit({'operation': 'evaluate.v4', 'experiment': self.exp.id, 'refs': [sa]}, launch=False)
        ev = self.evaluate('eval-a', a, sa, job_id=job.id)
        jobs.update(job.id, execution='succeeded', result={'evaluation_ids': [ev.id]})
        before = self.lab.workspace.journal_path.read_bytes()
        value = dispatch(self.lab, {'action': 'job.show', 'view': 'brief', 'payload': {'id': job.id}})
        self.assertEqual(value['discovery']['new_sequence_passes'], 1)
        self.assertIn(a, brief(value))
        self.assertIn('CDR1/2/3', brief(value))
        raw = dispatch(self.lab, {'action': 'job.show', 'view': 'json', 'payload': {'id': job.id}})
        self.assertNotIn('discovery', raw)
        self.assertEqual(before, self.lab.workspace.journal_path.read_bytes())

    def test_frozen_history_scope_cannot_include_later_passes(self):
        other = Lab.initialize(Path(self.temp.name) / 'other', 'arc-nl', 'arc-nl-vhh-exploration')
        # Current fixture is test-kind; explicitly scope it as owner for this test.
        from lab.history import scientific_identity
        scope = {'version': 1, 'mode': 'shared', 'target': 'arc-nl', 'sources': [{
            'path': str(self.lab.workspace.root), 'campaign_id': self.lab.campaign.id,
            'site': self.lab.campaign.site, 'contract_sha256': self.lab.campaign.contract_sha256,
            'scientific_identity': scientific_identity(self.lab), 'boundary': self.lab.store.boundary()}],
            'unavailable': [], 'deferred': []}
        f = Path(self.temp.name) / 'scope.json'
        write_json(f, scope)
        a, sa = self.variant()
        self.evaluate('eval-later', a, sa)
        install_scope(other, f)
        refs = Discovery(other).references(now())
        self.assertEqual({r['candidate_id'] for r in refs}, {self.seed.candidate_id})
        self.assertEqual(Discovery(other).compare(other.seed()['candidate_id'], refs)['nearest']['total_cdr_edits'], 0)

    def test_owner_selects_control_or_feedback_and_prompts_agree(self):
        for mode, output in [('standard', 'compact'), ('discovery', 'brief')]:
            args = parser().parse_args(['--root', str(Path(self.temp.name) / mode), '--target', 'arc-nl',
                '--site', 'arc-nl-vhh-exploration', '--kind', 'test', '--feedback', mode, '--init-only'])
            lab = prepare_campaign(args)
            self.assertIn('--format ' + output, (lab.workspace.root / '.bin/lab').read_text())
            prompt = build_prompt(lab, 'task', 100)
            self.assertEqual('本轮批次反馈' in prompt, mode == 'discovery')


if __name__ == '__main__':
    unittest.main()
