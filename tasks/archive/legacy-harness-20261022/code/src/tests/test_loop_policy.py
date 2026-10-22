"""The v0 near-miss policy: quota split, rule-based operator routing, dedup, bootstrap."""
import unittest

from loop.budget import allocate, make_budget
from loop.policy import NearMissPolicy
from utils import digest


def budget_doc(remaining, quota=None):
    return make_budget(100, 100 - remaining, 7200.0, None, 0.0, quota or {})


def near_miss(cid, failed_rules, checks=None):
    return {"id": cid, "sequence": "SEQ" + cid, "status": "fail",
            "structure_file": "workers/design/x/design.pdb", "operator": "resample_pose_cdr",
            "parent_id": None, "generation": 1, "params": {}, "round": 1, "cdr3": "GGG",
            "cdr_positions": [1, 2, 3], "cdr3_positions": [1, 2, 3],
            "failed_rules": failed_rules, "rules_passed": 15 - 1 - len(failed_rules),
            "short_circuited": None, "checks": checks or {}, "novelty": "new"}


def parent(cid):
    return {"id": cid, "sequence": "PARENT" + cid, "status": "pass",
            "structure_file": "workers/design/p/design.pdb", "operator": "resample_pose_cdr",
            "parent_id": None, "generation": 1, "params": {}, "round": 1, "cdr3": "GGG",
            "cdr_positions": [1, 2, 3], "cdr3_positions": [1, 2, 3],
            "failed_rules": [], "rules_passed": 15, "short_circuited": None,
            "checks": {}, "novelty": "new"}


def view(near=None, parents=None, passing=None, seed=None, pool_sequences=None):
    return {"schema_version": 1, "site": "s1", "seed": seed,
            "candidates": (near or []) + (parents or []),
            "sequences": pool_sequences or [], "parents": parents or [],
            "near_misses": near or [],
            "history": {"sequences": [], "passing": passing or [], "cdr3s": [], "runs": 1},
            "totals": {"proposed": 0, "scored": 0, "passed": 0}}


SEED = {"sequence": "SEEDSEQ", "structure_file": None, "cdr_positions": [1, 2, 3],
        "cdr3_positions": [1, 2, 3]}


def parity(cid):
    return int(digest(cid)[:8], 16) % 2


class AllocateTests(unittest.TestCase):
    def test_quota_shares_sum_to_remaining(self):
        for remaining in (1, 2, 3, 10, 120):
            allocation = allocate(remaining, {})
            self.assertEqual(sum(allocation.values()), remaining)
            self.assertEqual(set(allocation), {"exploit", "explore", "control"})
        self.assertEqual(allocate(10, {"exploit": 1.0, "explore": 0.0, "control": 0.0}),
                         {"exploit": 10, "explore": 0, "control": 0})
        self.assertEqual(allocate(0, {}), {"exploit": 0, "explore": 0, "control": 0})


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.policy = NearMissPolicy()

    def operators(self, actions):
        return [action["operator"] for action in actions]

    def test_empty_world_without_seed_returns_no_plan(self):
        self.assertEqual(self.policy.plan(view(), budget_doc(10)), [])

    def test_bootstrap_resamples_the_seed_pose(self):
        actions = self.policy.plan(view(seed=SEED), budget_doc(10))
        bootstrap = [action for action in actions if action["candidate_id"] is None]
        self.assertEqual(len(bootstrap), 1)
        self.assertEqual(bootstrap[0]["operator"], "resample_pose_cdr")
        self.assertEqual(bootstrap[0]["params"]["seed"], 20261019)

    def bootstrap_view(self, n_bootstraps):
        """A view where the seed bootstrap already produced n fruitless candidates."""
        cands = [{"id": f"boot-{i}", "sequence": f"BOOTSEQ{i}", "status": "fail",
                  "structure_file": "x.pdb", "operator": "resample_pose_cdr", "parent_id": None,
                  "generation": 1, "params": {}, "round": 1, "cdr3": "GGG",
                  "cdr_positions": [1], "cdr3_positions": [1], "failed_rules": ["ipsae"],
                  "rules_passed": 1, "short_circuited": "stage_i", "checks": {}, "novelty": "new"}
                 for i in range(n_bootstraps)]
        v = view(seed=SEED)
        v["candidates"] = cands
        v["sequences"] = [c["sequence"] for c in cands]
        return v

    def test_bootstrap_escalates_seed_and_temperature_after_an_empty_round(self):
        actions = self.policy.plan(self.bootstrap_view(self.policy.children), budget_doc(10))
        bootstrap = [action for action in actions if action["candidate_id"] is None]
        self.assertEqual(len(bootstrap), 1)
        self.assertEqual(bootstrap[0]["params"]["seed"], 20261019 + 7919)
        self.assertAlmostEqual(bootstrap[0]["params"]["temperature"], 0.3)

    def test_bootstrap_gives_up_after_max_attempts(self):
        from loop.policy import MAX_BOOTSTRAPS
        actions = self.policy.plan(self.bootstrap_view(self.policy.children * MAX_BOOTSTRAPS),
                                   budget_doc(10))
        self.assertEqual([a for a in actions if a["candidate_id"] is None], [])

    def test_confidence_only_failure_gets_a_resample_operator(self):
        candidate = near_miss("conf", ["ipsae"],
                              {"ipsae": {"value": 0.4, "op": "ge", "threshold": 0.6}})
        actions = self.policy.plan(view(near=[candidate], seed=SEED), budget_doc(10))
        exploit = [action for action in actions if action.get("candidate_id") == "conf"]
        self.assertEqual(len(exploit), 1)
        self.assertIn(exploit[0]["operator"], ("resample_pose_cdr", "resample_pose_cdr3"))

    def test_hydrophobicity_failure_gets_directed_point(self):
        checks = {"interface_hydrophobicity": {"value": 30.0, "op": "ge", "threshold": 45},
                  "surface_hydrophobicity": {"value": 0.5, "op": "le", "threshold": 0.4}}
        candidate = near_miss("hydro", ["interface_hydrophobicity", "surface_hydrophobicity"], checks)
        actions = self.policy.plan(view(near=[candidate], seed=SEED), budget_doc(10))
        exploit = [action for action in actions if action.get("candidate_id") == "hydro"]
        self.assertEqual(self.operators(exploit), ["directed_point"])

    def test_pose_failure_is_downweighted_not_banned(self):
        candidate = near_miss("pose", ["sc_rmsd"], {"sc_rmsd": {"value": 9.0, "op": "lt", "threshold": 6.0}})
        seen = set()
        for _ in range(6):
            for action in self.policy.plan(view(near=[candidate], seed=SEED), budget_doc(10)):
                if action.get("candidate_id") == "pose":
                    seen.add(action["operator"])
        if parity("pose"):
            self.assertEqual(seen, {"resample_pose_cdr3"})
        else:
            self.assertEqual(seen, set())

    def test_quota_split_is_enforced(self):
        near = [near_miss(f"nm-{index}", ["ipsae"],
                          {"ipsae": {"value": 0.4, "op": "ge", "threshold": 0.6}}) for index in range(20)]
        budget = budget_doc(10)
        budget["quota"] = {"exploit": 0.7, "explore": 0.2, "control": 0.1}
        actions = self.policy.plan(view(near=near, parents=[parent("p1")], seed=SEED), budget)
        self.assertEqual(len(actions), 10)
        self.assertEqual(len([a for a in actions if a["operator"] == "reproduce"]), 0)
        self.assertEqual(len([a for a in actions if a.get("candidate_id") == "p1"]), 2)

    def test_control_quota_reproduces_history_passing_sequences(self):
        passing = [{"sequence": "HISTORICPASS", "run": "old-run-001"}]
        actions = self.policy.plan(view(passing=passing, seed=SEED), budget_doc(10))
        controls = [action for action in actions if action["operator"] == "reproduce"]
        self.assertEqual(len(controls), 1)
        self.assertEqual(controls[0]["params"]["sequence"], "HISTORICPASS")
        self.assertEqual(controls[0]["params"]["from_run"], "old-run-001")

    def test_control_never_reproduces_a_sequence_already_in_the_pool(self):
        passing = [{"sequence": "INPOOL", "run": "old-run-001"}]
        actions = self.policy.plan(view(passing=passing, seed=SEED, pool_sequences=["INPOOL"]),
                                   budget_doc(10))
        self.assertEqual([a for a in actions if a["operator"] == "reproduce"], [])

    def test_exploit_slots_roll_into_explore_when_near_misses_run_out(self):
        budget = budget_doc(10)
        actions = self.policy.plan(view(parents=[parent("p1"), parent("p2")], seed=SEED), budget)
        resamples = [a for a in actions if a["operator"] == "resample_pose_cdr3" and a.get("candidate_id")]
        self.assertEqual(len(resamples), 8 + 1)  # 7 unfilled exploit + 2 explore... minus seed slot competition

    def test_a_round_never_plans_more_than_max_actions(self):
        near = [near_miss(f"nm-{index}", ["ipsae"],
                          {"ipsae": {"value": 0.4, "op": "ge", "threshold": 0.6}}) for index in range(60)]
        actions = self.policy.plan(view(near=near, parents=[parent("p1")], seed=SEED),
                                   budget_doc(120))
        self.assertLessEqual(len(actions), self.policy.max_actions)
