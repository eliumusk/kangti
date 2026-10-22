"""Pure contract tests for the BoltzGen adapter; GPU execution is smoke-tested separately."""
from pathlib import Path
import tempfile
import unittest

from lab.tools.boltzgen import (_design_spec, _environment, _match_cif,
                                _metric_summary, _settings)


class BoltzgenContractTests(unittest.TestCase):
    def test_defaults_are_explicit(self):
        self.assertEqual(_settings({}), {
            "scaffold": "7eow", "num_designs": 16, "budget": 8,
        })

    def test_payload_is_narrow_and_budget_cannot_exceed_designs(self):
        with self.assertRaisesRegex(ValueError, "unknown generate fields"):
            _settings({"protocol": "protein-anything"})
        with self.assertRaisesRegex(ValueError, "unknown scaffold"):
            _settings({"scaffold": "made-up"})
        with self.assertRaisesRegex(ValueError, "between 1 and 4"):
            _settings({"num_designs": 4, "budget": 5})

    def test_design_spec_fixes_target_a_and_uses_requested_scaffold(self):
        text = _design_spec(Path("/data/target.pdb"), Path("/data/7xl0.yaml"))
        self.assertIn('path: "/data/target.pdb"', text)
        self.assertIn("id: A", text)
        self.assertIn('path:\n        - "/data/7xl0.yaml"', text)

    def test_metrics_are_small_scalars_and_keep_filter_flags(self):
        metrics = _metric_summary({
            "final_rank": "2",
            "design_to_target_iptm": "0.71",
            "design_ptm": "nan",
            "pass_filter_rmsd_filter": "True",
            "unrelated": "ignored",
        })
        self.assertEqual(metrics, {
            "final_rank": 2,
            "design_to_target_iptm": 0.71,
            "design_ptm": None,
            "pass_filter_rmsd_filter": True,
        })

    def test_cif_matching_accepts_rank_prefix_but_not_ambiguity(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            one = directory / "rank0003_design_17.cif"
            one.write_text("data_x\n")
            self.assertEqual(_match_cif({"file_name": "design_17.cif"}, [one]), one)
            two = directory / "rank0004_design_17.cif"
            two.write_text("data_x\n")
            self.assertIsNone(_match_cif({"file_name": "design_17.cif"}, [one, two]))

    def test_child_environment_removes_inherited_pythonpath(self):
        old = __import__("os").environ.get("PYTHONPATH")
        try:
            __import__("os").environ["PYTHONPATH"] = "/bad/numpy"
            environment = _environment("GPU-test")
            self.assertNotIn("PYTHONPATH", environment)
            self.assertEqual(environment["CUDA_VISIBLE_DEVICES"], "GPU-test")
        finally:
            if old is None:
                __import__("os").environ.pop("PYTHONPATH", None)
            else:
                __import__("os").environ["PYTHONPATH"] = old


if __name__ == "__main__":
    unittest.main()
