"""New targets must retain scientific gates and use their own real inputs."""
import copy
from pathlib import Path
import tempfile
import unittest

from kangti.campaign.config import load_campaign_config, validate_config
from kangti.campaign.planning import validate_plan
from kangti.io import digest, read_json, write_json
from kangti.runtime.container import docker_command
from kangti.scoring.measure import prediction_input, validate_design
from kangti.records.report import compare_cohort

ROOT = Path(__file__).resolve().parents[1]


class MultiTargetTests(unittest.TestCase):
    def test_overnight_report_deduplicates_hits_and_keeps_inner_passes_provisional(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run, cohort = root / "run", root / "night"
            write_json(cohort / "cohort.json", {"campaigns": [str(run)], "series": []})
            write_json(run / "config.json", {"targets": [{"id": "epitope", "antigen_id": "fixture"}]})
            write_json(run / "reward.json", {"version": "fixture"})
            write_json(run / "state.json", {"status": "running"})
            candidates = [{"id": "candidate", "sequence": "ACDE"}]
            passed = {"id": "candidate", "status": "pass", "failed_rules": [], "unavailable_rules": []}
            for i in range(3):
                task = run / "round-000/tasks" / str(i)
                attempt = task / "attempt-01"
                work = attempt / "work"
                status = {"task_id": str(i), "target_id": "epitope", "status": "evaluated", "attempt": 1,
                          "workspace": str(work), "inner_calls": []}
                if i < 2:
                    write_json(attempt / "evaluation/candidates.json", candidates)
                    status.update(evaluation={"complete_batch": True, "candidates": [passed]},
                                  pipeline_replay={"status": "replayed", "candidate_sha256": digest(candidates)})
                else:
                    status["status"] = "running"
                    output = work / "reward"
                    write_json(output / "call.json", {"tool": "reward", "status": "completed", "output": str(output)})
                    write_json(output / "reward-report.json", {"complete_batch": True, "pass_rate": 1, "candidates": [passed]})
                write_json(task / "status.json", status)
            result = compare_cohort(cohort)
            row = result["targets"][0]
            self.assertEqual(result["state"]["status"], "running")
            self.assertEqual(row["independent_evaluations"], 2)
            self.assertEqual(row["independent_pass_observations"], 2)
            self.assertEqual(row["unique_passing_sequences"], 1)
            self.assertEqual(row["inner_pass_observations"], 1)
            self.assertFalse(result["warnings"])

    def test_rules_unchanged_and_each_target_uses_its_own_msa(self):
        baseline = read_json(ROOT / "configs/rewards/pdl1-v2.json")
        self.assertEqual(digest(baseline), "f97e6d2a250ef9f3e121b38d224c326d61741a5422927f3001a26e15d7cf6691")
        configs = [load_campaign_config(ROOT, f"configs/campaigns/{a}-overnight.json")[0] for a in ("il3", "il20")]
        for cfg in configs:
            reward = read_json(ROOT / cfg["reward_config"])
            self.assertEqual(reward["rules"], baseline["rules"])
            for target in cfg["targets"]:
                candidate = {"sequence": target["seed_binder_sequence"]}
                data = prediction_input(ROOT, reward["measurement_protocol"], target, candidate)
                self.assertEqual(data["sequences"][0]["protein"]["sequence"], target["chain_sequences"]["A"])
                self.assertEqual(data["sequences"][1]["protein"]["unpairedMsa"], "")
                # A valid checksum for a different antigen must still fail.
                other = configs[1] if cfg is configs[0] else configs[0]
                with self.assertRaisesRegex(ValueError, "query"):
                    prediction_input(ROOT, reward["measurement_protocol"], other["targets"][0], candidate)
        self.assertFalse(set(configs[0]["gpu_ids"]) & set(configs[1]["gpu_ids"]))
        self.assertFalse({0, 1} & set(configs[0]["gpu_ids"] + configs[1]["gpu_ids"]))

    def test_constructs_are_canonical_and_seed_poses_are_not_claimed_as_binders(self):
        for antigen, length in (("il3", 112), ("il20", 152)):
            canonical = read_json(ROOT / f"data/targets/{antigen}/sources/uniprot.json")["sequence"]["value"]
            for target in read_json(ROOT / f"configs/targets/{antigen}.json")["targets"]:
                sequence = target["chain_sequences"]["A"]
                self.assertEqual(len(sequence), length)
                self.assertIn(sequence, canonical)
                validate_design({"sequence": target["seed_binder_sequence"]}, target, ROOT / target["structure_file"])
                evidence = target["input_provenance"]
                self.assertFalse(evidence["prepared_seed_is_known_binder"])
                self.assertFalse(evidence["seed_pose"]["reward_used"])
                if antigen == "il20":
                    self.assertEqual(len(evidence["receptor_contacts"]), len(target["hotspots"]))
                    self.assertTrue(all(c["minimum_heavy_atom_distance"] < 4.5 for c in evidence["receptor_contacts"]))

    def test_planner_cannot_spend_all_tasks_on_one_epitope(self):
        cfg = load_campaign_config(ROOT, "configs/campaigns/il20-overnight.json")[0]
        targets = cfg["targets"]
        task = {"id": "first", "target_id": targets[0]["id"], "prompt": "test", "direction": "test",
                "parent_task_id": "", "gpu_calls": 2, "timeout_seconds": 60}
        with self.assertRaisesRegex(ValueError, "coverage"):
            validate_plan({"tasks": [task | {"id": str(i)} for i in range(4)]}, cfg, [])
        plan = {"tasks": [task | {"id": str(i), "target_id": targets[i//2]["id"]} for i in range(4)]}
        self.assertEqual(validate_plan(plan, cfg, []), plan)
        self.assertEqual(validate_plan({"tasks": []}, cfg, []), {"tasks": []})
        with self.assertRaisesRegex(ValueError, "coverage"):
            validate_config(cfg | {"tasks_per_round": 3})

    def test_protocol_msa_is_mounted_readonly_for_agent_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for name in ("toolchain", "attempt/work", "attempt/control", "data/il20"):
                (root / name).mkdir(parents=True, exist_ok=True)
            write_json(root / "attempt/work/task.json", {})
            write_json(root / "schema.json", {})
            (root / "data/il20/target.a3m").write_text(">test\nACDE\n")
            write_json(root / "attempt/control/tool-context.json", {
                "reward": {"measurement_protocol": {"target_msa": {"path": "data/il20/target.a3m"}}}})
            cfg = {"toolbox": {"readonly_mounts": []}}
            env = {k: str(root / "shared/cache") for k in ("HF_HOME", "TORCH_HOME", "XDG_CACHE_HOME")}
            cmd, _ = docker_command(root, cfg, root / "attempt/work", root / "schema.json",
                                     ["python3"], env, authenticate=False)
            self.assertIn(f"type=bind,src={root}/data/il20/target.a3m,dst={root}/data/il20/target.a3m,readonly", cmd)
            self.assertFalse(any("pdl1" in part for part in cmd))


if __name__ == "__main__":
    unittest.main()
