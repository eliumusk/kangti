"""File conversions and old mislabeled records cannot turn predictions into designs."""
from dataclasses import replace
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from lab import Lab
from lab.api import dispatch
from lab.domain import Evaluation, Prediction
from lab.operations import Operations
from kernel.utils import now


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.lab = Lab.initialize(Path(self.temp.name) / 'campaign', 'arc-nl', 'arc-nl-vhh-exploration', kind='test')
        self.exp = self.lab.start_experiment('Check provenance under file transformations')
        self.seed = self.lab.get(self.lab.seed()['structure_id'])
        self.sequence = self.lab.get(self.seed.candidate_id).sequence

    def coordinates(self, path, *, moved_binder=False, converted=False):
        lines = []
        for line in self.lab.workspace.path(self.seed.path).read_text().splitlines():
            if line.startswith('ATOM'):
                x, y, z = [float(line[a:b]) for a, b in [(30, 38), (38, 46), (46, 54)]]
                if moved_binder and line[21] == 'B':
                    x += 13
                if converted:
                    x, y, z = -y + 30, x + 20, z + 10
                    line = line[:21] + {'A': 'X', 'B': 'Y'}[line[21]] + f'{int(line[22:26])+100:4d}' + line[26:]
                line = line[:30] + f'{x:8.3f}{y:8.3f}{z:8.3f}' + line[54:]
            if line.startswith(('ATOM', 'END')):
                lines.append(line)
        path.write_text('REMARK changed formatting\n' + '\n'.join(lines) + '\n')
        return path

    def prediction(self):
        path = self.coordinates(self.lab.workspace.root / 'scratch/prediction.pdb', moved_binder=True)
        batch = self.lab.register_batch(self.exp.id, 'predict.af3', [{'sequence': self.sequence, 'structure_file': str(path)}],
                                       source={'tool': 'predict'}, role='prediction')
        return self.lab.get(batch.items[0]['structure_id'])

    def assert_blocked(self, ref):
        ops = Operations(self.lab)
        with patch.object(ops, '_call') as call:
            with self.assertRaisesRegex(ValueError, 'Prediction output'):
                ops.run({'operation': 'evaluate.v4', 'refs': [ref], 'experiment': self.exp.id})
            call.assert_not_called()

    def test_prepare_preserves_prediction_after_rotation_chain_rename_and_renumber(self):
        pred = self.prediction()
        raw = self.coordinates(self.lab.workspace.root / 'scratch/renamed.pdb', moved_binder=True, converted=True)
        from Bio.PDB import MMCIFIO, PDBParser
        cif = raw.with_suffix('.cif')
        writer = MMCIFIO()
        writer.set_structure(PDBParser(QUIET=True).get_structure('converted', str(raw)))
        writer.save(str(cif))
        for path in (raw, cif):
            with self.subTest(format=path.suffix):
                result = Operations(self.lab).run({'operation': 'structure.prepare', 'experiment': self.exp.id,
                                                  'file': str(path.relative_to(self.lab.workspace.root)),
                                                  'parameters': {'target_chain': 'X', 'binder_chain': 'Y'}})
                batch = self.lab.get(result['data']['candidate_set_id'])
                structure = self.lab.get(batch.items[0]['structure_id'])
                self.assertEqual(structure.role, 'prediction')
                self.assertEqual(structure.parent_id, pred.id)
                self.assert_blocked(batch.id)
        self.assertEqual(self.lab.resolve([self.seed.id])[0][1].id, self.seed.id)

    def test_import_copy_with_external_citation_cannot_launder_prediction(self):
        pred = self.prediction()
        copied = self.lab.workspace.root / 'scratch/copy.pdb'
        shutil.copyfile(self.lab.workspace.path(pred.path), copied)
        batch = dispatch(self.lab, {'action': 'import', 'payload': {
            'kind': 'structure', 'file': 'scratch/copy.pdb', 'experiment': self.exp.id,
            'source': {'url': 'https://example.org/claimed-source'}}})
        self.assertEqual(self.lab.get(batch['items'][0]['structure_id']).role, 'prediction')
        self.assert_blocked(batch['id'])

    def test_old_mislabeled_copy_is_rejected_without_rewriting_history(self):
        pred = self.prediction()
        old = replace(pred, id='struct-old-copy', role='design', source={'tool': 'structure.prepare'}, created_at=now())
        self.lab.store.put(old)
        before = self.lab.workspace.journal_path.read_bytes()
        self.assert_blocked(old.id)
        self.assertEqual(self.lab.workspace.journal_path.read_bytes(), before)

    def test_new_sequence_design_can_use_prediction_as_parent_without_losing_lineage(self):
        pred = self.prediction()
        path = self.lab.workspace.root / 'scratch/mutant.pdb'
        lines = []
        for line in self.lab.workspace.path(pred.path).read_text().splitlines():
            if line.startswith('ATOM') and line[21] == 'B' and int(line[22:26]) == 1:
                line = line[:17] + 'ALA' + line[20:]
            lines.append(line)
        path.write_text('\n'.join(lines) + '\n')
        sequence = 'A' + self.sequence[1:]
        batch = self.lab.register_batch(self.exp.id, 'structure.repack', [{'sequence': sequence,
            'structure_file': str(path), 'parent_structure_id': pred.id, 'parent_ids': [pred.candidate_id]}],
            source={'tool': 'design'})
        candidate, structure = self.lab.resolve([batch.id])[0]
        self.assertNotEqual(candidate.id, pred.candidate_id)
        self.assertEqual(structure.role, 'design')
        self.assertEqual(structure.parent_id, pred.id)
        self.assertEqual(Operations(self.lab)._source({'source': pred.id})[1].id, pred.id)

    def test_v4_internal_prediction_artifact_is_also_protected(self):
        directory = self.lab.workspace.root / 'artifacts/evaluation/test/candidates' / self.seed.candidate_id
        directory.mkdir(parents=True)
        path = self.coordinates(directory / 'prediction.pdb', moved_binder=True)
        evaluation = Evaluation(id='eval-internal', created_at=now(), candidate_id=self.seed.candidate_id,
                                structure_id=self.seed.id, experiment_id=self.exp.id,
                                contract_sha256=self.lab.campaign.contract_sha256, verdict='fail', checks={},
                                failed_rules=[], source={'outputs': {'output': 'artifacts/evaluation/test'}})
        self.lab.store.put(evaluation)
        batch = self.lab.register_batch(self.exp.id, 'imported', [{'sequence': self.sequence, 'structure_file': str(path)}],
                                       source={'description': 'copied feedback'})
        self.assert_blocked(batch.id)
        self.assertEqual(self.lab.get(batch.items[0]['structure_id']).source['prediction_origin']['evaluation_id'], evaluation.id)

    def test_prediction_ancestry_survives_a_changed_backbone(self):
        pred = self.prediction()
        batch = self.lab.register_batch(self.exp.id, 'custom', [{'sequence': self.sequence,
                                       'structure_file': self.seed.path, 'parent_structure_id': pred.id}],
                                       source={'description': 'derived pose'})
        self.assert_blocked(batch.id)

    def test_matching_later_prediction_does_not_invalidate_an_existing_reference(self):
        self.lab.register_batch(self.exp.id, 'predict.af3', [{'sequence': self.sequence,
            'structure_file': self.seed.path}], source={'tool': 'predict'}, role='prediction')
        batch = self.lab.register_batch(self.exp.id, 'imported', [{'sequence': self.sequence,
            'structure_file': self.seed.path}], source={'description': 'reuse the known reference'})
        self.assertEqual(self.lab.resolve([batch.id])[0][1].role, 'design')

    def test_copy_registered_during_prediction_is_not_treated_as_an_earlier_design(self):
        from lab.jobs import Jobs
        jobs = Jobs(self.lab)
        job = jobs.submit({'operation': 'predict.af3', 'experiment': self.exp.id,
                           'refs': [self.seed.candidate_id]}, launch=False)
        jobs.update(job.id, execution='running', started_at=now())
        path = self.coordinates(self.lab.workspace.root / 'scratch/early-copy.pdb', moved_binder=True)
        copied = self.lab.register_batch(self.exp.id, 'prepare', [{'sequence': self.sequence,
            'structure_file': str(path)}], source={'description': 'copy before prediction receipt'})
        pred = self.prediction()
        self.lab.store.put(Prediction(id='pred-later-receipt', created_at=now(), candidate_id=pred.candidate_id,
            structure_id=pred.id, model='af3', protocol={}, metrics={}, source={'tool': 'predict'}, job_id=job.id))
        self.assert_blocked(copied.id)


if __name__ == '__main__':
    unittest.main()
