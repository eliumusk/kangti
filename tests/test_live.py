from pathlib import Path
import json
import tempfile
import unittest

from kangti.agents.kimi import validate_result
from kangti.io import read_json
from kangti.campaign.schema import RESULT

ROOT = Path(__file__).resolve().parents[1]


class LiveSubmissionTests(unittest.TestCase):
    def test_selected_structure_ignores_only_af3_export_timestamp(self):
        from kangti.scoring.measure import same_structure_export
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "a.cif", Path(tmp) / "b.cif"
            fixture = ('_ma_model_list.model_group_name "AlphaFold-beta (3.0.4 @ 2026-09-29 16:56:32)"\n'
                       'ATOM 1 C CA ALA A 1 2.000 3.000 4.000\n')
            first.write_text(fixture)
            second.write_text(fixture.replace("16:56:32", "16:56:33"))
            self.assertTrue(same_structure_export(first, second))
            for old, new in (("2.000", "2.001"), ("3.0.4", "3.0.5"), ("ALA", "GLY")):
                second.write_text(fixture.replace("16:56:32", "16:56:33").replace(old, new))
                self.assertFalse(same_structure_export(first, second))

    def test_full_precision_sample_selection_and_all_artifacts_remain_checked(self):
        from kangti.scoring.measure import selected_artifacts
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "candidate_ranking_scores.csv").write_text("seed,sample,ranking_score\n7,0,0.167\n7,1,0.169\n")
            for i in range(2):
                sample = f"seed-7_sample-{i}"
                d = base / sample; d.mkdir()
                for suffix, text in {"model.cif": f"fixture atom coordinates {i}\n",
                                     "confidences.json": json.dumps({"fixture_sample": i}),
                                     "summary_confidences.json": '{"ranking_score":0.17}'}.items():
                    (d / f"candidate_{sample}_{suffix}").write_text(text)
                    if i == 1:
                        (base / f"candidate_{suffix}").write_text(text)
            protocol = {"af3_seeds": [7], "num_diffusion_samples": 2}
            selected_artifacts(base, protocol)
            for suffix in ("model.cif", "confidences.json", "summary_confidences.json"):
                path = base / f"candidate_{suffix}"; original = path.read_text()
                path.write_text("changed fixture")
                with self.assertRaisesRegex(ValueError, "highest-ranked"):
                    selected_artifacts(base, protocol)
                path.write_text(original)
            with self.assertRaisesRegex(ValueError, "sample count"):
                selected_artifacts(base, protocol | {"num_diffusion_samples": 3})

    def test_candidate_sequence_must_match_real_coordinates_and_frozen_constraints(self):
        from research.legacy_pilot import validate_design
        from kangti.scoring.metrics.structures import pdb_sequences
        target = read_json(ROOT / "research/configs/targets/pdl1-kn035.json")["targets"][0]
        seed = ROOT / target["structure_file"]
        sequences = pdb_sequences(seed)
        self.assertEqual(sequences["A"], target["chain_sequences"]["A"])
        self.assertEqual(sequences["B"], target["seed_binder_sequence"])
        candidate = {"id": "test", "sequence": sequences["B"]}
        with self.assertRaisesRegex(ValueError, "genuine seed variant"):
            validate_design(candidate, target, seed)
        # A plausible new sequence cannot be paired with unchanged seed coordinates.
        candidate["sequence"] = sequences["B"][:28] + "T" + sequences["B"][29:]
        with self.assertRaisesRegex(ValueError, "coordinates do not match"):
            validate_design(candidate, target, seed)
        for position, new in [(1, "A"), (33, "A"), (29, "C")]:
            value = list(sequences["B"])
            value[position - 1] = new
            candidate["sequence"] = "".join(value)
            with self.assertRaisesRegex(ValueError, "CDR/cysteine"):
                validate_design(candidate, target, seed)

    def test_ambiguous_chain_or_numbering_is_rejected(self):
        from kangti.scoring.metrics.structures import pdb_sequences
        source = (ROOT / "data/pilots/pdl1-kn035/seed-complex.pdb").read_text()
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "wrong.pdb"
            file.write_text("\n".join(line[:21] + "C" + line[22:] if line.startswith("ATOM") and line[21] == "B" else line
                                       for line in source.splitlines()) + "\n")
            with self.assertRaisesRegex(ValueError, "target A followed by binder B"):
                pdb_sequences(file)

    def test_kimi_final_file_schema_rejects_incomplete_or_extra_fields(self):
        value = {"status": "completed", "summary": "ok", "workflow": "actual command",
                 "candidates_file": "candidates.json", "blockers": []}
        validate_result(value, RESULT)
        for wrong in [value | {"metrics": {}}, {k: v for k, v in value.items() if k != "workflow"},
                      value | {"status": "success"}, value | {"blockers": "none"}]:
            with self.assertRaises(ValueError):
                validate_result(wrong, RESULT)


if __name__ == "__main__":
    unittest.main()
