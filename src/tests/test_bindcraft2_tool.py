"""BindCraft2 tool tests: registration, CLI wiring, settings, zero-accepted path.

The generator contract: VHH modality + forced targeting, hotspots default from
the target spec, zero accepted designs is a completed result with funnel stats.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


class Bindcraft2RegistrationTests(unittest.TestCase):
    def test_registered_in_lab_registry(self):
        from lab.registry import OPERATIONS
        names = OPERATIONS
        for expected in ("generate.bindcraft2", "generate.boltzgen", "measure.esmfold2", "predict.chai"):
            self.assertIn(expected, names)

    def test_action_surface_is_design_only(self):
        from lab.tools.bindcraft2 import Bindcraft2Tool
        tool = Bindcraft2Tool()
        self.assertEqual(list(tool.actions), ["design"])
        self.assertIn("forced targeting", tool.actions["design"]["description"])


class Bindcraft2SettingsTests(unittest.TestCase):
    def _context(self, target="gsn"):
        return type("C", (), {"workspace": type("W", (), {"context": lambda self: {"target": {"hotspots": [85, 74, 83]}}})()})()

    def test_defaults_from_target_spec(self):
        from lab.tools.bindcraft2 import _settings
        context = self._context()
        settings = _settings({}, context)
        self.assertEqual(settings["final_designs"], 2)
        self.assertEqual(settings["max_trajectories"], 40)
        self.assertTrue(settings["hotspots"].replace(",", "").isdigit())
        self.assertTrue(len(settings["hotspots"].split(",")) >= 3)  # gsn has 3 hotspots

    def test_bounds_validated(self):
        from lab.tools.bindcraft2 import _settings
        context = type("C", (), {"campaign": type("M", (), {"target": "gsn"})()})()
        for bad in (0, 21, "3"):
            with self.assertRaises(ValueError):
                _settings({"final_designs": bad}, context)
        for bad in (0, 201):
            with self.assertRaises(ValueError):
                _settings({"max_trajectories": bad}, context)

    def test_hotspots_format_validated(self):
        from lab.tools.bindcraft2 import _settings
        context = type("C", (), {"campaign": type("M", (), {"target": "gsn"})()})()
        with self.assertRaises(ValueError):
            _settings({"hotspots": "not,numbers"}, context)
        settings = _settings({"hotspots": "85,74,83"}, context)
        self.assertEqual(settings["hotspots"], "85,74,83")


class Bindcraft2CliTests(unittest.TestCase):
    def test_cli_parser_accepts_bindcraft2(self):
        from lab.cli import parser
        args = parser().parse_args(["generate", "--method", "bindcraft2", "--experiment", "exp-test", "--final-designs", "3",
                                    "--max-trajectories", "60"])
        self.assertEqual((args.command, args.method), ("generate", "bindcraft2"))
        self.assertEqual(args.final_designs, 3)
        self.assertEqual(args.max_trajectories, 60)


class ZeroAcceptedTests(unittest.TestCase):
    def test_zero_accepted_is_completed_with_stats(self):
        # the docstring contract: no 3_Ranked CSV + trajectories present
        # => summary carries the funnel, designs list empty, no exception
        import tempfile
        from lab.tools import bindcraft2 as module
        with tempfile.TemporaryDirectory() as raw:
            work = Path(raw)
            project = work / "results"
            (project / "1_Trajectories").mkdir(parents=True)
            (project / "1_Trajectories" / "!_Trajectories.csv").write_text(
                "trajectory,design,length\n1,d1,127\n2,d2,129\n")
            context = type("C", (), {
                "workspace": type("W", (), {
                    "root": work,
                    "path": lambda self=None, p=None: work / p,
                })(),
            })()
            outputs = module._materialize(context, work, project, {"run_id": "r"})
            self.assertEqual(outputs["summary"], {"trajectories": 2, "accepted": 0})
            self.assertEqual(outputs["designs"], [])


if __name__ == "__main__":
    unittest.main()
