"""The fleet dispatcher: panel enumeration, lane shape, status parsing and summary."""
import json
from pathlib import Path
import tempfile
import unittest

from fleet import completed_sites, lane_command, lanes_for, outcome, panel, summarize, tsv
from settings import ROOT


class Options:
    def __init__(self, **overrides):
        self.workers, self.label, self.hours, self.task, self.python = 2, "panel10", 3, None, "python3"
        self.__dict__.update(overrides)


class PanelTests(unittest.TestCase):
    def test_panel_reads_every_site_from_the_targets_themselves(self):
        # il20 has two sites and does not follow the <target>-vhh-exploration pattern,
        # which is exactly why the panel is read from target.json instead of guessed.
        units = panel(ROOT)
        self.assertEqual(len(units), len({site for _, site in units}))
        self.assertIn(("il20", "il20-il20ra-site"), units)
        self.assertIn(("il20", "il20-il20rb-site"), units)

    def test_only_and_limit_filter_the_panel(self):
        self.assertEqual(panel(ROOT, only=["il20"]), [("il20", "il20-il20ra-site"), ("il20", "il20-il20rb-site")])
        self.assertEqual(panel(ROOT, only=["il20-il20rb-site"]), [("il20", "il20-il20rb-site")])
        self.assertEqual(len(panel(ROOT, limit=3)), 3)


class LaneTests(unittest.TestCase):
    def config(self):
        return {"hosts": [{"name": "nodeA", "ip": "10.0.0.1", "gpus": 2},
                          {"name": "nodeB", "ip": "10.0.0.2", "gpus": 8}]}

    def test_a_lane_carries_its_host_gpus_and_locality(self):
        lanes = lanes_for(self.config(), Options(hosts=None, lanes_per_host=2, hours=3), "nodeB")
        self.assertEqual([lane["name"] for lane in lanes], ["nodeA#1", "nodeA#2", "nodeB#1", "nodeB#2"])
        self.assertEqual(lanes[0]["gpus"], "0,1")
        self.assertEqual(lanes[2]["gpus"], "0,1,2,3,4,5,6,7")
        self.assertFalse(lanes[0]["local"])
        self.assertTrue(lanes[2]["local"])
        self.assertEqual(lanes[0]["timeout"], 3 * 3600 + 900)

    def test_hosts_flag_selects_a_subset_and_no_cap_means_no_timeout(self):
        lanes = lanes_for(self.config(), Options(hosts=["nodeA"], lanes_per_host=1, hours=None), "nodeA")
        self.assertEqual([lane["name"] for lane in lanes], ["nodeA#1"])
        self.assertIsNone(lanes[0]["timeout"])

    def test_command_shape_drops_the_cap_when_there_is_none(self):
        lane = {"name": "nodeA#1", "gpus": "0,1", "ip": "10.0.0.1", "local": True, "timeout": None}
        argv = lane_command("pdl1", "pdl1-vhh-exploration", lane, Options(hours=None), ROOT)
        self.assertEqual(argv[:6], ["python3", str(ROOT / "src/run.py"), "--target", "pdl1", "--site", "pdl1-vhh-exploration"])
        self.assertIn("--gpus", argv)
        self.assertIn("0,1", argv)
        self.assertNotIn("--hours", argv)


class OutcomeTests(unittest.TestCase):
    def test_status_comes_from_the_last_json_line_not_the_run_path(self):
        stdout = "/data/.../runs/20261013-pdl1-vhh-panel10-001\n{\"run\": \"x\", \"status\": \"incomplete\"}\n"
        self.assertEqual(outcome(stdout, 0), "incomplete")
        self.assertEqual(outcome("no json at all\n", 1), "failed")
        self.assertEqual(outcome("no json at all\n", 0), "completed")


class SummaryTests(unittest.TestCase):
    def report(self, candidates, complete=True):
        report = {"candidates": candidates}
        if not complete:
            report["measurement_complete"] = False
        return report

    def candidate(self, cid, sequence, status):
        return {"id": cid, "sequence": sequence, "status": status, "failed_rules": [], "unavailable_rules": []}

    def build(self, tmp):
        run = Path(tmp) / "runs" / "20261013-pdl1-vhh-panel10-001"
        (run / "workers" / "task" / "reward-01").mkdir(parents=True)
        (run / "run.json").write_text(json.dumps({"label": "panel10", "site": "pdl1-vhh-exploration"}))
        (run / "workers" / "task" / "reward-01" / "reward-report.json").write_text(json.dumps(
            self.report([self.candidate("a", "SEQ-A", "pass"), self.candidate("b", "SEQ-B", "fail"),
                         self.candidate("c", "SEQ-C", "incomplete"), self.candidate("a-again", "SEQ-A", "pass")])))
        (run / "workers" / "task" / "reward-02").mkdir()
        (run / "workers" / "task" / "reward-02" / "reward-report.json").write_text(
            json.dumps(self.report([self.candidate("d", "SEQ-D", "pass")], complete=False)))
        other = Path(tmp) / "runs" / "20261013-pdl1-vhh-otherlabel-001"
        other.mkdir()
        (other / "run.json").write_text(json.dumps({"label": "otherlabel", "site": "pdl1-vhh-exploration"}))
        (Path(tmp) / "runs" / "20261013-not-a-run").mkdir()
        return run

    def test_summary_dedupes_sequences_skips_unfinished_panels_and_ignores_other_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(tmp)
            rows = summarize(tmp, "panel10")
        self.assertEqual(list(rows), ["pdl1-vhh-exploration"])
        self.assertEqual(rows["pdl1-vhh-exploration"],
                         {"runs": 1, "submitted": 3, "evaluated": 2, "passed": 1, "unfinished_panels": 1})

    def test_rows_are_only_the_label_that_was_asked_for(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.build(tmp)
            self.assertEqual(summarize(tmp, "otherlabel"), {
                "pdl1-vhh-exploration": {"runs": 1, "submitted": 0, "evaluated": 0, "passed": 0, "unfinished_panels": 0}})

    def build_repeat(self, tmp, order):
        """One run whose single candidate the reward chain measured twice, disagreeing."""
        run = Path(tmp) / "runs" / "20261015-pdl1-vhh-panel10-001"
        (run / "workers").mkdir(parents=True)
        (run / "run.json").write_text(json.dumps({"label": "panel10", "site": "pdl1-vhh-exploration"}))
        verdicts = {"reward-a": "incomplete", "reward-b": "pass"}
        for name in order:
            panel = run / "workers" / "task" / name
            panel.mkdir(parents=True)
            # No `sequence` field, which is what a reward report actually looks like, so
            # the candidate is keyed by id and both panels describe the same candidate.
            (panel / "reward-report.json").write_text(json.dumps(self.report(
                [{"id": "r1", "status": verdicts[name], "failed_rules": [], "unavailable_rules": []}])))
        return run

    def test_a_candidate_measured_twice_settles_on_its_most_informative_verdict(self):
        # `incomplete` means "no verdict", not a fifth outcome, so the run's answer is
        # `pass` however the walk reaches the two panels -- the count must not depend on
        # the order the directories were created or listed in.
        for order in (("reward-a", "reward-b"), ("reward-b", "reward-a")):
            with self.subTest(order=order):
                with tempfile.TemporaryDirectory() as tmp:
                    self.build_repeat(tmp, order)
                    rows = summarize(tmp, "panel10")["pdl1-vhh-exploration"]
                self.assertEqual((rows["submitted"], rows["evaluated"], rows["passed"]), (1, 1, 1))

    def test_completed_sites_are_scoped_to_the_label(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.build(tmp)
            record = json.loads((run / "run.json").read_text())
            (run / "run.json").write_text(json.dumps(record | {"status": "completed"}))
            self.assertEqual(completed_sites(tmp, "panel10"), {"pdl1-vhh-exploration"})
            self.assertEqual(completed_sites(tmp, "otherlabel"), set())

    def test_tsv_has_one_row_per_site_and_a_header(self):
        rows = {"a-site": {"runs": 1, "submitted": 2, "evaluated": 2, "passed": 1, "unfinished_panels": 0}}
        self.assertEqual(tsv(rows).splitlines()[0],
                         "site\truns\tsubmitted\tevaluated\tpassed\tunfinished_panels")
        self.assertEqual(tsv(rows).splitlines()[1], "a-site\t1\t2\t2\t1\t0")


if __name__ == "__main__":
    unittest.main()
