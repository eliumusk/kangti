"""The connection layer: episode command, counters, recipe rendering, results.

Nothing here launches a container or a GPU: the layer only renders `src/run.py`
arguments and reads what a run already left on disk, which is exactly why the
counters can be checked against `fleet.summarize` on the same synthetic run.
"""
import json
from pathlib import Path
import tempfile
import time
import unittest

import env.adapter as adapter
from env.episode import COMMAND_KEYS, episode_command, read_episode, reward_totals
from fleet import summarize
from settings import ROOT


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


def panel(**overrides):
    report = {"measurement_complete": True, "reward_version": "test",
              "failed_rule_counts": {"ipsae": 2, "sc_rmsd": 0},
              "short_circuit_counts": {"stage_i": 2},
              "candidates": [{"id": "c1", "status": "pass"}, {"id": "c2", "status": "fail"},
                             {"id": "c3", "status": "incomplete"}]}
    report.update(overrides)
    return report


def episode_tree(root, name, label, site, reports, status="completed"):
    """A run directory with the record and reward panels a driver would meet."""
    run = Path(root) / "runs" / name
    write(run / "run.json", {"status": status, "label": label, "site": site,
                             "target": site.split("-")[0],
                             "started_at": "2026-10-16T01:00:00+00:00",
                             "finished_at": "2026-10-16T01:30:00+00:00",
                             "sessions": [{"id": "main"}, {"id": "child"}],
                             "truncated_sessions": ["child"]})
    for index, report in enumerate(reports):
        write(run / "workers" / "route-a" / f"reward-{index:02d}" / "reward-report.json", report)
    return run


class CommandTests(unittest.TestCase):
    def test_command_names_the_run_and_isolates_history_by_default(self):
        argv = episode_command(ROOT, "python3", "20261016-pdl1-rsi-001", "pdl1",
                               "pdl1-vhh-exploration", workers=2, gpus="0,1", hours=0.5)
        self.assertEqual(argv[:2], ["python3", str(ROOT / "src/run.py")])
        pairs = [argv[index:index + 2] for index in range(len(argv) - 1)]
        for pair in (["--target", "pdl1"], ["--site", "pdl1-vhh-exploration"],
                     ["--name", "20261016-pdl1-rsi-001"], ["--history", "none"],
                     ["--workers", "2"], ["--gpus", "0,1"], ["--hours", "0.5"]):
            self.assertIn(pair, pairs)

    def test_omitted_options_are_omitted_and_an_empty_gpu_list_is_kept(self):
        argv = episode_command(ROOT, "python3", "episode", "pdl1", "pdl1-vhh-exploration", gpus="")
        self.assertIn("--gpus", argv)          # '' means CPU-only, not "use the default"
        self.assertEqual(argv[argv.index("--gpus") + 1], "")
        self.assertNotIn("--hours", argv)
        self.assertNotIn("--task", argv)


class CounterTests(unittest.TestCase):
    def test_an_episode_counts_the_same_candidates_the_batch_table_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = episode_tree(tmp, "20261016-pdl1-rsi-001", "rsi", "pdl1-vhh-exploration",
                               [panel(), panel(candidates=[{"id": "c1", "status": "pass"}])])
            totals = reward_totals(run)
            self.assertEqual((totals["submitted"], totals["evaluated"], totals["passed"]), (3, 2, 1))
            self.assertEqual(totals["failed_rules"]["ipsae"], 4)
            self.assertEqual(totals["short_circuit"], {"stage_i": 4})
            row = summarize(tmp, "rsi")["pdl1-vhh-exploration"]
            self.assertEqual((row["submitted"], row["evaluated"], row["passed"]),
                             (totals["submitted"], totals["evaluated"], totals["passed"]))

    def test_a_panel_the_call_is_still_extending_is_skipped_not_counted_short(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = episode_tree(tmp, "20261016-pdl1-rsi-001", "rsi", "pdl1-vhh-exploration",
                               [panel(measurement_complete=False)])
            totals = reward_totals(run)
            self.assertEqual(totals["unfinished"], 1)
            self.assertEqual(totals["submitted"], 0)
            self.assertEqual(summarize(tmp, "rsi")["pdl1-vhh-exploration"]["unfinished_panels"], 1)


class ObservationTests(unittest.TestCase):
    def test_observation_reads_the_record_and_the_panels(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = episode_tree(tmp, "20261016-pdl1-rsi-001", "rsi", "pdl1-vhh-exploration", [panel()])
            observation = read_episode(run)
            self.assertEqual(observation.episode, "20261016-pdl1-rsi-001")
            self.assertEqual(observation.site, "pdl1-vhh-exploration")
            self.assertEqual(observation.score, observation.passed)
            self.assertEqual((observation.sessions, observation.truncated), (2, 1))
            self.assertEqual(observation.seconds, 1800.0)
            self.assertEqual(observation.status, "completed")

    def test_an_episode_that_never_started_is_reported_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            observation = read_episode(Path(tmp) / "nothing-here")
            self.assertEqual(observation.status, "missing")
            self.assertEqual(observation.passed, 0)


class RecipeTests(unittest.TestCase):
    def test_sites_are_resolved_against_the_panel_the_targets_declare_now(self):
        entries = adapter.episodes({"sites": ["il20-il20rb-site"], "label": "rsi", "hours": 0.5})
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual((entry["target"], entry["site"]), ("il20", "il20-il20rb-site"))
        self.assertEqual(entry["hours"], 0.5)
        self.assertEqual(entry["history"], "none")
        today = time.strftime("%Y%m%d", time.gmtime())
        # The launcher's own naming rule: date, site slug (the trailing -site is dropped), label, index.
        self.assertTrue(entry["name"].startswith(f"{today}-il20-il20rb-rsi-"), entry["name"])

    def test_a_site_without_a_target_raises_instead_of_being_skipped(self):
        with self.assertRaises(KeyError):
            adapter.episodes({"sites": ["not-a-site"], "label": "rsi"})

    def test_a_per_episode_option_wins_over_the_recipe_default(self):
        entries = adapter.episodes({"label": "rsi", "hours": 3,
                                    "episodes": [{"target": "pdl1", "site": "pdl1-vhh-exploration",
                                                  "hours": 0.5}]})
        self.assertEqual(entries[0]["hours"], 0.5)
        self.assertEqual(entries[0]["history"], "none")

    def test_plan_stages_point_at_the_run_record_the_launcher_will_write(self):
        recipe = {"sites": ["il20-il20rb-site"], "label": "rsi", "hours": 0.5}
        stage, = adapter.plan(recipe).stages
        entry, = adapter.episodes(recipe)
        self.assertEqual(stage.name, entry["name"])
        self.assertEqual(stage.expected, (ROOT / "runs" / entry["name"] / "run.json",))
        self.assertIn("--site", stage.command)

    def test_an_episode_renders_a_command_of_strings_on_its_own(self):
        # A smoke run died on exactly this: the recipe's label never reached the entry,
        # so the argv carried a None and Popen refused it after the state was written.
        entry, = adapter.episodes({"sites": ["pdl1-vhh-exploration"], "label": "rsi"})
        argv = episode_command(ROOT, "python3", **{key: entry.get(key) for key in COMMAND_KEYS})
        self.assertTrue(all(isinstance(argument, str) for argument in argv), argv)
        self.assertEqual(argv[argv.index("--label") + 1], "rsi")


class ResultsTests(unittest.TestCase):
    def test_reconcile_takes_a_finished_episode_from_disk_not_from_memory(self):
        # A driver that is killed mid-episode leaves its state at `pending`; run.py keeps
        # going and writes the record itself, so resuming has to believe the disk.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            episode_tree(root, "20261016-pdl1-rsi-001", "rsi", "pdl1-vhh-exploration", [panel()])
            state = {"label": "rsi", "episodes": [{"name": "20261016-pdl1-rsi-001",
                                                  "status": "pending"}]}
            observation, = adapter.reconcile(state, root=root)
            self.assertEqual(observation.status, "completed")
            self.assertEqual(state["episodes"][0]["status"], "completed")
            self.assertEqual(state["episodes"][0]["observation"]["passed"], 1)

    def test_results_add_up_the_episodes_the_run_root_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for index in (1, 2):
                episode_tree(root, f"20261016-pdl1-rsi-00{index}", "rsi", "pdl1-vhh-exploration",
                             [panel()])
            run_root = root / "driver"
            write(run_root / "state.json", {"label": "rsi", "episodes": [
                {"name": "20261016-pdl1-rsi-001"}, {"name": "20261016-pdl1-rsi-002"},
                {"name": "20261016-pdl1-rsi-003"}]})
            report = adapter.results(run_root, root=root)
            self.assertEqual(report["totals"]["passed"], 2)
            self.assertEqual(report["totals"]["submitted"], 6)
            self.assertEqual(report["totals"]["episodes"], 3)
            # An episode that never started is visible as missing, not as a zero-score run.
            self.assertEqual([item["status"] for item in report["episodes"]],
                             ["completed", "completed", "missing"])


if __name__ == "__main__":
    unittest.main()
