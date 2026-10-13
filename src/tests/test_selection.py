import tempfile
import unittest
import json
from pathlib import Path

class LiveSubmissionTests(unittest.TestCase):
    def test_selected_structure_ignores_only_af3_export_timestamp(self):
        from biology.predict import same_structure_export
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
        from biology.predict import selected_artifacts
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
