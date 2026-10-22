"""Replay must reject journal states that cannot be interpreted safely."""
from dataclasses import asdict
from pathlib import Path
import tempfile
import unittest

from lab import Lab
from lab.domain import Evaluation, Experiment
from lab.memory import MemoryStateError


class MemoryCorruptionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "site")
        self.experiment = self.lab.start_experiment("hypothesis")

    def tearDown(self):
        self.temporary.cleanup()

    def test_unknown_event_type_is_rejected(self):
        self.lab.journal.append("future_unimplemented_event", {})
        with self.assertRaisesRegex(MemoryStateError, "unknown journal event"):
            Lab.open(self.root)

    def test_campaign_mismatch_is_rejected(self):
        foreign = Experiment(
            id="exp-foreign", campaign_id="campaign-foreign", hypothesis="foreign",
            created_at="2026-01-01T00:00:00Z")
        self.lab.journal.append("experiment_started", {"experiment": asdict(foreign)})
        with self.assertRaisesRegex(MemoryStateError, "different campaign"):
            Lab.open(self.root)

    def test_dangling_evaluation_is_rejected(self):
        evaluation = Evaluation(
            id="eval-dangling", campaign_id=self.lab.campaign.id,
            experiment_id=self.experiment.id, candidate_id="cand-missing",
            requested_at="2026-01-01T00:00:00Z")
        self.lab.journal.append("evaluation_requested", {"evaluation": asdict(evaluation)})
        with self.assertRaisesRegex(MemoryStateError, "unknown candidate"):
            Lab.open(self.root)

    def test_duplicate_experiment_is_rejected(self):
        self.lab.journal.append("experiment_started", {
            "experiment": asdict(self.experiment),
        })
        with self.assertRaisesRegex(MemoryStateError, "duplicate experiment"):
            Lab.open(self.root)


if __name__ == "__main__":
    unittest.main()
