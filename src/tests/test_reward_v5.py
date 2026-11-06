import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from biology.v5_reward import check_configuration, clash_counts, evaluate_candidate, evaluate_seed
from utils import read_json


class RewardV5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reward = read_json(ROOT / "src/biology/reward_v5.json")
        cls.reward["version"] = "v5-test"
        check_configuration(cls.reward)

    def metrics(self):
        return {"sc_rmsd": 2.0, "clashes": 1, "pdockq2": 0.49,
                "external_plddt": 0.7, "external_iptm": 0.65,
                "external_ptm": 0.7, "external_pae": 9.0, "ipsae": 0.7,
                "binder_near_hotspot": True, "cdr3_hotspot_contacts": 1,
                "percent_interface_cdr": 0.5, "interface_shape_comp": 0.6,
                "interface_hbonds": 3, "surface_hydrophobicity": 0.4,
                "interface_hydrophobicity": 20, "clashes_interface": 0,
                "clashes_core": 0, "clashes_peripheral_flexible": 1}

    def seed(self, seed, model="alphafold3", **changes):
        return {"seed": seed, "model": model, "status": "completed", "metrics": self.metrics() | changes}

    def candidate(self, passed_models=5, failed=False):
        return evaluate_candidate(self.reward, "candidate", [
            {"model": name, "seeds": [self.seed(seed, name) for seed in range(5)]}
            if index < passed_models else
            {"model": name, "seeds": [self.seed(seed, name, ipsae=0.5) for seed in range(5)]}
            if not failed else
            {"model": name, "seeds": [self.seed(seed, name, clashes_interface=1) for seed in range(5)]}
            for index, name in enumerate(["alphafold3", "protenix", "boltz2", "chai1", "mol1"])])

    def test_expert_thresholds_and_advisory_relaxation(self):
        result = evaluate_seed(self.reward, self.metrics())
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["clash_status"], "clean_with_local_issue")
        self.assertEqual(set(result["advisory_failures"]), {"clashes", "interface_hydrophobicity"})

    def test_interface_or_core_clash_is_structurally_bad(self):
        for name in ("clashes_interface", "clashes_core"):
            metrics = self.metrics() | {name: 1}
            result = evaluate_seed(self.reward, metrics)
            self.assertEqual(result["status"], "pass")
            self.assertEqual(result["clash_status"], "bad")
        self.assertEqual(self.candidate(0, failed=True)["status"], "fail")

    def test_four_of_five_models_can_pass(self):
        self.assertEqual(self.candidate(4)["status"], "pass")
        self.assertEqual(self.candidate(3)["status"], "review")

    def test_missing_model_and_seed_are_incomplete(self):
        result = self.candidate()
        result["models"][0]["seeds"].pop()
        repaired = evaluate_candidate(self.reward, "candidate", result["models"])
        self.assertEqual(repaired["status"], "incomplete")
        self.assertIsNone(repaired["per_structure_pass_rate"])

    def test_boolean_is_not_a_numeric_confidence_score(self):
        result = evaluate_seed(self.reward, self.metrics() | {"external_iptm": True})
        self.assertEqual(result["status"], "incomplete")
        self.assertIn("external_iptm", result["unavailable_rules"])

    def test_clash_location_precedence(self):
        counts, _ = clash_counts(
            [(("A", 3), ("B", 7)), (("A", 9), ("A", 20))],
            {("A", 3), ("B", 7)}, {("A", 9), ("A", 20)})
        self.assertEqual(counts, {"interface": 1, "core": 1, "peripheral_flexible": 0})


if __name__ == "__main__":
    unittest.main()
