"""Target facts preserve boundaries, scientific context and explicit reuse provenance."""
from pathlib import Path
from dataclasses import replace
import json
import tempfile
import unittest
from unittest.mock import patch

from lab import Lab
from lab.api import dispatch
from lab.domain import Evaluation, Note
from lab.history import History, configure
from lab.queries.history import show, brief
from lab.queries.journal import show as show_journal
from lab.launch import build_prompt
from lab.store import StoreError
from kernel.utils import now, write_json


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.previous = self.new('first/arc/campaign')
        self.exp = self.previous.start_experiment('A previous observation')
        self.seed = self.previous.get(self.previous.seed()['structure_id'])
        self.record('eval-before', 'fail')
        self.current = self.new('second/arc/campaign')

    def new(self, name, target='arc-nl', site='arc-nl-vhh-exploration'):
        return Lab.initialize(self.root / name, target, site)

    def record(self, identity, verdict):
        self.previous.store.put(Evaluation(id=identity, created_at=now(), candidate_id=self.seed.candidate_id,
            structure_id=self.seed.id, experiment_id=self.exp.id, contract_sha256=self.previous.campaign.contract_sha256,
            verdict=verdict, checks={'ipsae': {'value': .2, 'status': 'fail'}}, failed_rules=['ipsae'], source={'tool': 'fixture'}))

    def test_nested_target_pool_inherits_facts_but_not_later_updates(self):
        unrelated = self.new('third/isg/campaign', 'isg15', 'isg15-vhh-exploration')
        scope = configure(self.current, roots=[self.root])
        self.assertEqual([s['campaign_id'] for s in scope['sources']], [self.previous.campaign.id])
        self.record('eval-after', 'pass')
        view = show(History(self.current), {'verdict': 'fail'})
        self.assertEqual(len(view['rows']), 1)
        self.assertEqual(view['rows'][0]['evaluation']['id'], 'eval-before')
        self.assertTrue(view['rows'][0]['compatible_with_current'])
        self.assertNotIn(unrelated.campaign.id, str(view))
        self.assertEqual(show(History(self.current), {'verdict': 'pass'})['rows'], [])
        configure(self.current, roots=[self.root])
        self.assertEqual(show(History(self.current), {'verdict': 'pass'})['rows'][0]['evaluation']['id'], 'eval-after')

    def test_isolated_scope_keeps_own_history_without_other_campaigns(self):
        configure(self.current, mode='isolated', roots=[self.root])
        view = show(History(self.current), {})
        self.assertEqual([r['campaign_id'] for r in view['campaigns']], [self.current.campaign.id])
        with self.assertRaisesRegex(ValueError, 'outside'):
            History(self.current).import_object(self.previous.campaign.id, self.seed.id, 'exp-any')

    def test_import_uses_captured_object_and_requires_new_evaluation(self):
        configure(self.current, roots=[self.root])
        exp = self.current.start_experiment('Reuse a prior input explicitly')
        batch = dispatch(self.current, {'action': 'import', 'payload': {'kind': 'history',
            'campaign': self.previous.campaign.id, 'object': self.seed.id, 'experiment': exp.id}})
        structure = self.current.get(batch['items'][0]['structure_id'])
        self.assertEqual(structure.sha256, self.seed.sha256)
        self.assertEqual(structure.source['history']['campaign_id'], self.previous.campaign.id)
        self.assertEqual(self.current.list('evaluation'), [])
        later = self.previous.register_batch(self.exp.id, 'imported', [{'sequence': self.previous.get(self.seed.candidate_id).sequence,
            'structure_file': self.seed.path}], source={'description': 'future object'})
        with self.assertRaisesRegex(ValueError, 'captured history'):
            History(self.current).import_object(self.previous.campaign.id, later.items[0]['structure_id'], exp.id)

    def test_failed_metrics_expose_root_cause_and_advisory_semantics(self):
        output = self.current.workspace.root / 'artifacts/evaluation/missing'
        write_json(output / 'metrics.json', {'candidates': [{'id': self.current.seed()['candidate_id'], 'error': 'numbering failed'}]})
        exp = self.current.start_experiment('Observe a missing measurement')
        seed = self.current.seed()
        self.current.store.put(Evaluation(id='eval-missing', created_at=now(), candidate_id=seed['candidate_id'],
            structure_id=seed['structure_id'], experiment_id=exp.id, contract_sha256=self.current.campaign.contract_sha256,
            verdict='incomplete', checks={'ipsae': {'value': None, 'status': 'unavailable'}}, failed_rules=[],
            source={'outputs': {'output': 'artifacts/evaluation/missing'}}))
        rows = dispatch(self.current, {'action': 'show', 'payload': {'kind': 'results', 'verdict': 'incomplete'}})['rows']
        self.assertEqual(rows[0]['evaluation']['measurement_error'], 'numbering failed')
        self.assertEqual(rows[0]['evaluation']['rule_modes']['interface_hydrophobicity'], 'advisory')
        self.assertEqual(rows[0]['evaluation']['unavailable_rules'], ['ipsae'])

    def test_startup_includes_plain_facts_and_corrupt_prefix_is_reported(self):
        configure(self.current, roots=[self.root])
        prompt = build_prompt(self.current, 'Research freely', 100)
        self.assertIn('eval-before', str(show(History(self.current), {})))
        self.assertIn('target_experience', prompt)
        self.assertIn(self.previous.campaign.id, prompt)
        path = self.previous.workspace.journal_path
        path.write_text(path.read_text().replace('A previous observation', 'A changed observation'))
        view = show(History(self.current), {})
        self.assertTrue(view['unavailable'])
        with self.assertRaises(StoreError):
            History(self.current).import_object(self.previous.campaign.id, self.seed.id, 'exp-any')

    def test_history_is_facts_and_journal_is_explicit(self):
        self.previous.note(self.exp.id, 'first interpretation')
        self.previous.note(self.exp.id, 'second interpretation')
        configure(self.current, roots=[self.root])
        factual = show(History(self.current), {'verdict': 'fail', 'limit': 1})
        self.assertNotIn('unverified_historical_notes', factual)
        journal = show_journal(History(self.current), {'ids': [self.previous.campaign.id], 'limit': 1})
        self.assertEqual(len(journal['rows']), 1)
        self.assertEqual(journal['matching_rows'], 3)

    def test_note_volume_does_not_change_factual_response_or_startup(self):
        configure(self.current, roots=[self.root])
        history = History(self.current)
        before = show(history, {'verdict': 'fail', 'limit': 1})
        notes = [Note(id=f'note-volume-{i}', created_at=now(), experiment_id=self.exp.id,
                      text='UNTESTED INTERPRETATION ' * 1000) for i in range(60)]
        self.previous.store.put(*notes)
        configure(self.current, roots=[self.root])
        after = show(History(self.current), {'verdict': 'fail', 'limit': 1})
        self.assertEqual(before['rows'], after['rows'])
        self.assertEqual(after['matching_rows'], 1)
        self.assertNotIn('UNTESTED INTERPRETATION', json.dumps(after))
        self.assertLess(abs(len(json.dumps(after)) - len(json.dumps(before))), 100)
        self.assertIn('journal_command', after['campaigns'][-1])
        prompt = build_prompt(self.current, 'Research freely', 100)
        self.assertNotIn('UNTESTED INTERPRETATION', prompt)
        self.assertIn('lab show journal ' + self.previous.campaign.id, prompt)

    def test_journal_paginates_records_before_projection_and_preserves_boundary(self):
        notes = [Note(id=f'note-page-{i:02d}', created_at=now(), experiment_id=self.exp.id,
                      text=f'observation {i}', evidence_ids=[self.seed.id]) for i in range(55)]
        self.previous.store.put(*notes)
        configure(self.current, roots=[self.root])
        self.previous.note(self.exp.id, 'FUTURE NOTE')
        self.previous.close_experiment(self.exp.id, 'FUTURE CONCLUSION')
        history = History(self.current)
        first = show_journal(history, {'ids': [self.previous.campaign.id]})
        self.assertEqual(len(first['rows']), 20)
        self.assertEqual(first['matching_rows'], 56)
        self.assertEqual(first['next_offset'], 20)
        self.assertEqual(first['rows'][0]['status'], 'running')
        rows = list(first['rows'])
        offset = first['next_offset']
        while offset is not None:
            page = show_journal(history, {'ids': [self.previous.campaign.id], 'offset': offset})
            rows.extend(page['rows'])
            offset = page['next_offset']
        self.assertEqual(len({r['id'] for r in rows}), 56)
        self.assertNotIn('FUTURE', json.dumps(rows))
        self.assertEqual(rows[1]['evidence_ids'], [self.seed.id])
        self.assertEqual(first['campaign']['boundary'], history.config['sources'][0]['boundary'])
        with patch.object(Note, 'to_dict', autospec=True, wraps=None,
                          side_effect=AssertionError('off-page text was projected')):
            page = show_journal(history, {'ids': [self.previous.campaign.id], 'limit': 1})
        self.assertEqual(page['rows'][0]['kind'], 'experiment')

    def test_journal_respects_scope_and_does_not_modify_scientific_log(self):
        self.previous.note(self.exp.id, 'old note')
        configure(self.current, roots=[self.root])
        logs = {lab.workspace.journal_path: lab.workspace.journal_path.read_bytes()
                for lab in (self.previous, self.current)}
        command = {'action': 'show', 'payload': {'kind': 'journal', 'ids': [self.previous.campaign.id]}}
        result = dispatch(self.current, command)
        self.assertIn('old note', str(result))
        self.assertFalse(result['verified'])
        for path, content in logs.items():
            self.assertEqual(path.read_bytes(), content)
        configure(self.current, mode='isolated', roots=[self.root])
        with self.assertRaisesRegex(ValueError, 'outside'):
            dispatch(self.current, command)
        for ids in ([], ['campaign-unknown'], [self.current.campaign.id, self.previous.campaign.id]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                dispatch(self.current, {'action': 'show', 'payload': {'kind': 'journal', 'ids': ids}})

    def test_history_filters_and_sorts_before_pagination(self):
        batch = self.previous.register_batch(self.exp.id, 'fixture', [
            {'sequence': self.seed.chains['B'], 'structure_file': self.seed.path} for _ in range(3)],
            source={'description': 'pagination fixture'})
        base = self.previous.get('eval-before')
        self.previous.store.put(*[replace(base, id=f'eval-sort-{i}', structure_id=item['structure_id'],
            created_at=now(), verdict='pass', failed_rules=[], checks={'ipsae': {'value': score}})
            for i, (item, score) in enumerate(zip(batch.items, [.6, .8, .7]))])
        configure(self.current, roots=[self.root])
        result = show(History(self.current), {'verdict': 'pass', 'sort_by': 'metrics.ipsae',
                                            'descending': True, 'offset': 1, 'limit': 1})
        self.assertEqual(result['matching_rows'], 3)
        self.assertEqual(result['rows'][0]['metrics']['ipsae'], .7)
        self.assertEqual(result['next_offset'], 2)

    def test_startup_selects_recent_evidence_beyond_first_page_without_full_rows(self):
        batch = self.previous.register_batch(self.exp.id, 'fixture', [
            {'sequence': self.seed.chains['B'], 'structure_file': self.seed.path} for _ in range(55)],
            source={'description': 'startup fixture'})
        base = self.previous.get('eval-before')
        latest = replace(base, id='eval-late-pass', structure_id=batch.items[-1]['structure_id'],
                         created_at=now(), verdict='pass', failed_rules=[])
        self.previous.store.put(latest)
        configure(self.current, roots=[self.root])
        with patch('lab.queries.history.Facts.rows', side_effect=AssertionError('startup built full results')):
            view = brief(History(self.current))
        self.assertLessEqual(len(view['examples']), 8)
        passed = [r for r in view['examples'] if r['verdict'] == 'pass']
        self.assertEqual(passed[0]['structure_id'], latest.structure_id)
        self.assertTrue(any(r['verdict'] == 'fail' for r in view['examples']))

    def test_journal_rejects_fact_filters_and_invalid_pages(self):
        for query in ({'limit': 0}, {'offset': -1}, {'limit': True}, {'offset': False},
                      {'verdict': 'pass'}, {'sort_by': 'metrics.ipsae'}, {'failed_count': 0}):
            with self.subTest(query=query), self.assertRaises(ValueError):
                show_journal(History(self.current), {'ids': [self.current.campaign.id]} | query)

    def test_different_sites_are_visible_but_not_claimed_comparable(self):
        a = self.new('il20/first', 'il20', 'il20-il20ra-site')
        b = self.new('il20/second', 'il20', 'il20-il20rb-site')
        configure(b, roots=[self.root])
        view = show(History(b), {'site': a.campaign.site})
        self.assertEqual(len(view['campaigns']), 1)
        self.assertFalse(view['campaigns'][0]['compatible_with_current'])

    def test_history_import_does_not_convert_a_prediction_into_a_reference(self):
        batch = self.previous.register_batch(self.exp.id, 'predict.af3', [{
            'sequence': self.previous.get(self.seed.candidate_id).sequence, 'structure_file': self.seed.path}],
            source={'tool': 'predict'}, role='prediction')
        configure(self.current, roots=[self.root])
        exp = self.current.start_experiment('Reuse historical prediction with honest provenance')
        imported = History(self.current).import_object(self.previous.campaign.id, batch.items[0]['structure_id'], exp.id)
        with self.assertRaisesRegex(ValueError, 'Prediction output'):
            self.current.resolve([imported['id']])
        self.assertEqual(self.current.resolve([imported['id']], allow_prediction=True)[0][1].role, 'prediction')

    def test_sequence_only_set_results_include_parent_changes_and_native_metrics(self):
        exp = self.current.start_experiment('Inspect an explicit substitution')
        seed = self.current.get(self.current.seed()['candidate_id'])
        batch = self.current.register_batch(exp.id, 'mpnn', [{'sequence': 'A' + seed.sequence[1:],
            'parent_ids': [seed.id], 'source_structure_id': self.current.seed()['structure_id'],
            'metrics': {'score': .7}}], source={'tool': 'sample'})
        rows = dispatch(self.current, {'action': 'show', 'payload': {'kind': 'results', 'ids': [batch.id]}})['rows']
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['origins'][0]['changes_from_parents'][0]['substitutions'],
                         [{'position': 1, 'from': seed.sequence[0], 'to': 'A'}])
        self.assertEqual(rows[0]['native_metrics'][0]['metrics']['score'], .7)
        self.assertFalse(rows[0]['ready_for_evaluation'])

    def test_other_active_campaign_is_deferred_until_a_later_session(self):
        from lab.jobs import Jobs
        jobs = Jobs(self.previous)
        job = jobs.submit({'operation': 'inspect.input', 'refs': [self.seed.id]}, launch=False)
        scope = configure(self.current, roots=[self.root])
        self.assertEqual(scope['sources'], [])
        self.assertEqual(scope['deferred'][0]['campaign_id'], self.previous.campaign.id)
        jobs.cancel(job.id)
        self.assertEqual(show(History(self.current), {})['mode'], 'shared')
        self.assertEqual(show(History(self.current), {})['deferred'][0]['campaign_id'], self.previous.campaign.id)
        self.assertEqual(len(configure(self.current, roots=[self.root])['sources']), 1)


if __name__ == '__main__':
    unittest.main()
