"""Objects are atomic, immutable, pose-aware and bound to a single V4 campaign."""
from dataclasses import replace
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from lab import Lab
from lab.domain import Candidate, Evaluation, Prediction, Structure
from lab.store import StoreError
from lab.workspace import WorkspaceError
from kernel.config import ROOT
from kernel.utils import file_hash


class ObjectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.lab = Lab.initialize(Path(self.temp.name) / "campaign", "arc-nl", "arc-nl-vhh-exploration", kind="test")
        self.exp = self.lab.start_experiment("Check sequence identity separately from poses")
        self.seed = self.lab.workspace.root / "inputs/seed-complex.pdb"
        self.sequence = self.lab.workspace.context()["target"]["seed_binder_sequence"]
        self.source = {"url": "https://www.rcsb.org/structure/8QF4", "category": "imported"}

    def batch(self, **kwargs):
        return self.lab.register_batch(self.exp.id, "imported", [
            {"sequence": self.sequence, "structure_file": str(self.seed), **kwargs}], source=self.source)

    def test_two_poses_are_one_sequence_and_need_explicit_selection(self):
        first = self.batch()
        second = self.batch()
        self.assertEqual(first.items[0]["candidate_id"], second.items[0]["candidate_id"])
        self.assertNotEqual(first.items[0]["structure_id"], second.items[0]["structure_id"])
        self.assertEqual(len(self.lab.list("candidate")), 1)
        with self.assertRaisesRegex(ValueError, "select a Structure ID"):
            self.lab.resolve([first.items[0]["candidate_id"]])
        c, s = self.lab.resolve([first.id])[0]
        self.assertEqual(s.id, first.items[0]["structure_id"])
        self.assertEqual(c.sequence, self.sequence)
        reopened = Lab.open(self.lab.workspace.root)
        self.assertEqual(reopened.get(first.id), first)
        self.assertEqual(reopened.get(s.id).source["url"], self.source["url"])

    def test_sequence_only_batch_and_empty_generation_are_valid(self):
        batch = self.lab.register_batch(self.exp.id, "mpnn", [{"sequence": self.sequence}], source={"tool": "mpnn"})
        self.assertIsNone(batch.items[0]["structure_id"])
        with self.assertRaisesRegex(ValueError, "has no structure"):
            self.lab.resolve([batch.id])
        self.assertEqual(len(self.lab.resolve([batch.id], require_structure=False)), 1)
        empty = self.lab.register_batch(self.exp.id, "bindcraft2", [], source={"tool": "bindcraft2"},
                                       rejected=[{"reason": "native_filter", "count": 4}])
        self.assertEqual(empty.items, [])
        self.assertEqual(empty.rejected[0]["count"], 4)

    def test_batch_validation_cannot_append_partial_objects(self):
        before = self.lab.workspace.journal_path.read_bytes()
        with self.assertRaisesRegex(ValueError, "canonical"):
            self.lab.register_batch(self.exp.id, "imported", [
                {"sequence": self.sequence, "structure_file": str(self.seed)},
                {"sequence": "BADX"}], source=self.source)
        self.assertEqual(self.lab.workspace.journal_path.read_bytes(), before)
        with self.assertRaisesRegex(StoreError, "Missing candidate"):
            self.batch(parent_ids=["cand-missing"])
        self.assertEqual(self.lab.workspace.journal_path.read_bytes(), before)

    def test_source_coordinates_and_record_remain_immutable(self):
        batch = self.batch()
        c, s = self.lab.resolve([batch.id])[0]
        self.seed.write_text(self.seed.read_text() + "\n")
        self.assertEqual(file_hash(self.lab.workspace.path(s.path)), s.sha256)
        with self.assertRaisesRegex(StoreError, "immutable"):
            self.lab.store.put(replace(c, sequence="ACDE"))
        with self.assertRaisesRegex(ValueError, "target input has changed"):
            Lab.open(self.lab.workspace.root)

    def test_prediction_is_not_a_submitted_design(self):
        batch = self.lab.register_batch(self.exp.id, "af3", [
            {"sequence": self.sequence, "structure_file": str(self.seed)}], source={"tool": "af3"}, role="prediction")
        c, s = self.lab.resolve([batch.id], allow_prediction=True)[0]
        prediction = Prediction(id="pred-test", created_at=c.created_at, candidate_id=c.id,
                                structure_id=s.id, model="af3", protocol={"seed": 0}, metrics={}, source={"tool": "af3"})
        self.lab.store.put(prediction)
        with self.assertRaisesRegex(ValueError, "Prediction output"):
            self.lab.resolve([batch.id])
        with self.assertRaisesRegex(StoreError, "substitute"):
            self.lab.store.put(Evaluation(id="eval-test", created_at=c.created_at, candidate_id=c.id,
                                         structure_id=s.id, experiment_id=self.exp.id,
                                         contract_sha256=self.lab.campaign.contract_sha256, verdict="fail",
                                         checks={}, failed_rules=[], source={"tool": "v4"}))

    def test_frozen_contract_and_legacy_schema_rejection(self):
        envelope = self.lab.workspace.root / "inputs/contract.json"
        value = json.loads(envelope.read_text())
        value["context"]["reward"]["rules"][0]["threshold"] = -100
        envelope.write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, "contract has changed"):
            Lab.open(self.lab.workspace.root)
        old = Path(self.temp.name) / "old"
        old.mkdir()
        (old / "lab.json").write_text('{"campaign": {"schema_version": 1}}')
        with self.assertRaisesRegex(WorkspaceError, "Unsupported campaign schema"):
            Lab.open(old)

    def test_log_corruption_is_detected_and_existing_state_not_rewritten(self):
        self.batch()
        path = self.lab.workspace.journal_path
        content = path.read_text()
        path.write_text(content.replace("Check sequence identity", "Changed sequence identity"))
        with self.assertRaisesRegex(StoreError, "Transaction chain"):
            self.lab.store.read()

    def test_closed_experiment_cannot_receive_new_batch(self):
        self.lab.close_experiment(self.exp.id, "done")
        with self.assertRaisesRegex(ValueError, "missing or closed"):
            self.batch()

    def test_site_contract_drives_generator_hotspots(self):
        from lab.tools.base import ToolContext
        from lab.tools.bindcraft2 import _settings
        for site, expected in [('il20-il20ra-site', '36,39,43'), ('il20-il20rb-site', '83,86,90')]:
            lab = Lab.initialize(Path(self.temp.name) / site, 'il20', site, kind='test')
            context = ToolContext(lab.workspace, lab.campaign)
            self.assertEqual(_settings({}, context)['hotspots'], expected)

    def test_retired_shadow_target_cannot_import_its_expensive_protocol(self):
        with self.assertRaisesRegex(ValueError, 'retired V5'):
            Lab.initialize(Path(self.temp.name) / 'retired', 'isg15-v5', 'isg15-vhh-exploration', kind='test')


if __name__ == "__main__":
    unittest.main()
