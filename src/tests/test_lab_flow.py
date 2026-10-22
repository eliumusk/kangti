"""Vertical slice: journaled experiment, candidates, evaluation and memory."""
from pathlib import Path
import tempfile
import unittest

from lab import Lab


class LabFlowTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "campaign"
        self.lab = Lab.initialize(self.root, "cfl1", "cfl1-vhh-exploration",
                                  context={"reward": "fixed-v2"})

    def tearDown(self):
        self.temporary.cleanup()

    def structure(self, name="pose.pdb", text="ATOM      1  CA  ALA A   1\n"):
        path = self.root / name
        path.write_text(text)
        return name

    def test_complete_experiment_survives_replay(self):
        experiment = self.lab.start_experiment(
            "the failure is driven by pose rather than CDR3", tags=("pose",))
        structure_file = self.structure()
        candidate = self.lab.register_candidates(experiment.id, [{
            "sequence": "ACDEFGHIK",
            "structure_file": structure_file,
            "origin": {"tool": "test-generator", "arguments": {"seed": 7}},
            "metadata": {"epitope": "site-a"},
        }])[0]
        self.assertTrue(candidate.structure_file.startswith("artifacts/structures/"))
        self.assertTrue((self.root / candidate.structure_file).is_file())
        self.assertEqual(candidate.source_structure_file, structure_file)

        evaluation = self.lab.request_evaluations(
            experiment.id, [candidate.id], protocol="reward-v2")[0]
        self.assertEqual(evaluation.protocol, "reward-v2")
        completed = self.lab.complete_evaluation(
            evaluation.id, status="completed", verdict="fail",
            failed_rules=("sc_rmsd", "epitope"),
            checks={"sc_rmsd": 3.2}, artifacts={"report": "artifacts/report.json"})
        self.assertEqual(completed.status, "completed")
        self.assertEqual(completed.verdict, "fail")

        observation = self.lab.record_observation(
            experiment.id, "The pose is wrong; sequence looks compatible.",
            evidence=(candidate.structure_file,))
        self.assertEqual(observation.evidence, (candidate.structure_file,))
        closed = self.lab.close_experiment(experiment.id, "Change the pose source next.")
        self.assertEqual(closed.status, "completed")

        reopened = Lab.open(self.root)
        self.assertEqual(reopened.status()["events"], 6)
        self.assertEqual(reopened.status()["evaluation_status"]["completed"], 1)
        detail = reopened.memory.experiment_detail(experiment.id)
        self.assertEqual(detail["experiment"]["conclusion"], "Change the pose source next.")
        self.assertEqual(detail["candidates"][0]["candidate"]["id"], candidate.id)
        self.assertEqual(detail["candidates"][0]["evaluations"][0]["failed_rules"],
                         ("sc_rmsd", "epitope"))
        self.assertEqual(detail["observations"][0]["text"],
                         "The pose is wrong; sequence looks compatible.")

    def test_candidate_identity_is_content_addressed_and_reusable(self):
        first = self.lab.start_experiment("first")
        self.structure("a.pdb")
        self.structure("b.pdb")
        candidates = self.lab.register_candidates(first.id, [
            {"sequence": "ACDE", "structure_file": "a.pdb"},
            {"sequence": "ACDE", "structure_file": "b.pdb"},
        ])
        self.assertEqual(len(candidates), 1)
        candidate = candidates[0]
        self.assertEqual(candidate.source_structure_file, "a.pdb")

        second = self.lab.start_experiment("second")
        count = len(self.lab.journal.read())
        reused = self.lab.register_candidates(second.id, [
            {"sequence": "ACDE", "structure_file": "b.pdb"},
        ])[0]
        self.assertEqual(reused.id, candidate.id)
        self.assertEqual(len(self.lab.journal.read()), count + 1)
        self.assertEqual(set(self.lab.memory.candidate_experiments[candidate.id]),
                         {first.id, second.id})
        self.assertEqual([item.id for item in self.lab.memory.candidates_for(first.id)],
                         [candidate.id])
        self.assertEqual([item.id for item in self.lab.memory.candidates_for(second.id)],
                         [candidate.id])

    def test_candidate_lineage_cannot_be_reinterpreted(self):
        first = self.lab.start_experiment("parent experiment")
        self.structure("base.pdb")
        base = self.lab.register_candidates(first.id, [
            {"sequence": "ACDE", "structure_file": "base.pdb"},
        ])[0]
        self.structure("parent.pdb", "ATOM      2  CA  ALA A   2\n")
        parent = self.lab.register_candidates(first.id, [
            {"sequence": "ACDF", "structure_file": "parent.pdb"},
        ])[0]

        second = self.lab.start_experiment("conflicting lineage")
        with self.assertRaisesRegex(ValueError, "different lineage"):
            self.lab.register_candidates(second.id, [{
                "sequence": "ACDE", "structure_file": "base.pdb",
                "parent_ids": [parent.id],
            }])
        reopened = Lab.open(self.root)
        self.assertEqual(reopened.memory.candidates[base.id].parent_ids, ())

    def test_invalid_candidates_do_not_append_events(self):
        experiment = self.lab.start_experiment("invalid candidates")
        self.structure("pose.pdb")
        (self.root / "empty.pdb").write_text("")
        unsupported = self.root / "bad.txt"
        unsupported.write_text("ATOM\n")
        before = len(self.lab.journal.read())
        cases = [
            {"sequence": "ACDX", "structure_file": "pose.pdb"},
            {"sequence": "ACDE", "structure_file": "missing.pdb"},
            {"sequence": "ACDE", "structure_file": "../outside.pdb"},
            {"sequence": "ACDE", "structure_file": "empty.pdb"},
            {"sequence": "ACDE", "structure_file": "bad.txt"},
            {"sequence": "ACDE", "structure_file": "pose.pdb", "parent_ids": ["cand-missing"]},
        ]
        for case in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    self.lab.register_candidates(experiment.id, [case])
        self.assertEqual(len(self.lab.journal.read()), before)

    def test_closed_experiment_is_read_only_for_new_work(self):
        experiment = self.lab.start_experiment("close me")
        self.lab.close_experiment(experiment.id, "done", abandoned=True)
        self.structure("pose.pdb")
        with self.assertRaisesRegex(ValueError, "not running"):
            self.lab.register_candidates(experiment.id, [
                {"sequence": "ACDE", "structure_file": "pose.pdb"},
            ])
        with self.assertRaisesRegex(ValueError, "not running"):
            self.lab.request_evaluations(experiment.id, ["cand-missing"])
        with self.assertRaisesRegex(ValueError, "not running"):
            self.lab.close_experiment(experiment.id, "again")
        self.assertEqual(self.lab.memory.experiments[experiment.id].status, "abandoned")


if __name__ == "__main__":
    unittest.main()
