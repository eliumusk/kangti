import copy
import math
import unittest

from research.scripts.prepare_reward_calibration import flab_cases, germinal_case, observation


class CalibrationDataTests(unittest.TestCase):
    def test_blank_and_failed_assay_never_become_negatives(self):
        for value in (None, "", "Fail"):
            self.assertIsNone(observation(value, "BLI", "R2")["binding_label"])
        self.assertEqual(observation("non-binder", "BLI", "R2")["binding_label"], "reported_nonbinding")
        for value in (0, -1, math.nan, math.inf, True, "<10"):
            with self.assertRaises(ValueError):
                observation(value, "BLI", "R2")

    def test_disagreeing_assays_remain_separate(self):
        case = germinal_case("pdl1_scfv_s355469_abmpnn_4", "E02", "ACD:FGH",
                             "240 (SPR); non-binder (BLI)", "PD-L1 scFv", 27)
        self.assertEqual([(o["assay"], o["binding_label"]) for o in case["observations"]],
                         [("SPR", "reported_binding"), ("BLI", "reported_nonbinding")])
        self.assertEqual(case["observations"][0]["source_cell"], "'PD-L1 scFv'!E27")
        self.assertIsNone(case["target_sequence"])

    def test_related_redesigns_share_parent_group(self):
        a = germinal_case("nb_s206217_mpnn_2", "G9", "ACD", 1000, "PDL1 nanobody", 72)
        b = germinal_case("nb_s206217_mpnn_5", "H9", "ACE", 2200, "PDL1 nanobody", 73)
        self.assertEqual(a["parent_group"], b["parent_group"])
        self.assertEqual(a["split"], "development_only")
        with self.assertRaises(ValueError):
            germinal_case("nb_s1_mpnn_1", "A1", "ACD:EFG", 1, "PDL1 nanobody", 2)

    @staticmethod
    def rows():
        base = {"Antibody_Name": "Ab1", "heavy": "ACD", "light": "EFG", "antigen_seq": "HIK",
                "SPR kinetics - KD (nM)": "10", "Cell Display  - EC50 (nM)": "2", "fitness": "2"}
        return [dict(base, fitness="8")], [base]

    def test_spr_pkd_and_ec50_raw_units_are_not_interchanged(self):
        spr, ec50 = self.rows()
        cases = flab_cases(spr, ec50)
        self.assertEqual([o["value"] for o in cases[0]["observations"]], [10, 2])
        self.assertEqual([o["unit"] for o in cases[0]["observations"]], ["nM", "nM"])
        spr[0]["fitness"] = "10"
        with self.assertRaises(ValueError):
            flab_cases(spr, ec50)

    def test_failed_spr_not_a_negative_despite_positive_ec50(self):
        _, ec50 = self.rows()
        ec50[0]["SPR kinetics - KD (nM)"] = "Fail"
        case = flab_cases([], ec50)[0]
        self.assertIsNone(case["observations"][0]["binding_label"])
        self.assertEqual(case["observations"][1]["binding_label"], "reported_binding")

    def test_sequence_and_duplicate_id_mismatches_fail_closed(self):
        spr, ec50 = self.rows()
        bad = copy.deepcopy(spr)
        bad[0]["heavy"] = "ACE"
        with self.assertRaises(ValueError):
            flab_cases(bad, ec50)
        with self.assertRaises(ValueError):
            flab_cases(spr + spr, ec50)
        with self.assertRaises(ValueError):
            flab_cases(spr, ec50 + ec50)


if __name__ == "__main__":
    unittest.main()
