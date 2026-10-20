"""The operator registry: pure expansion of actions into candidate specs."""
import unittest

from loop.operators import OPERATORS, positions_ranges

CDR = [26, 27, 28, 51, 52, 97, 98, 99]
CDR3 = [97, 98, 99]


def parent_view(sequence="QVQLCGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGTVSS",
                failed_rules=None, checks=None, cdr3="GGG"):
    cdr3_positions = list(range(len(sequence) - 2, len(sequence) + 1))
    candidate = {"id": "parent-1", "sequence": sequence, "status": "fail",
                 "structure_file": "workers/design/parent-1/design.pdb",
                 "operator": "resample_pose_cdr", "parent_id": None, "generation": 1,
                 "cdr_positions": cdr3_positions, "cdr3_positions": cdr3_positions,
                 "cdr3": cdr3, "failed_rules": failed_rules or [], "rules_passed": 14,
                 "short_circuited": None, "checks": checks or {}}
    return {"schema_version": 1, "site": "s1", "seed": None, "candidates": [candidate],
            "sequences": [sequence],
            "history": {"sequences": [], "passing": [], "cdr3s": []}}


def action(operator, candidate_id="parent-1", **params):
    count = params.pop("count", 3)
    return {"operator": operator, "candidate_id": candidate_id, "params": params, "count": count}


class RangesTests(unittest.TestCase):
    def test_positions_ranges(self):
        self.assertEqual(positions_ranges([]), "")
        self.assertEqual(positions_ranges([5]), "5")
        self.assertEqual(positions_ranges([26, 27, 28, 51, 52, 97]), "26-28,51-52,97")


class DirectedPointTests(unittest.TestCase):
    def test_surface_hydrophobicity_swaps_non_cdr_hydrophobic_to_polar(self):
        sequence = "A" * 20 + "L" + "A" * 40 + "L" + "A" * 10
        checks = {"surface_hydrophobicity": {"value": 0.55, "status": "fail", "op": "le", "threshold": 0.4}}
        view = parent_view(sequence=sequence, failed_rules=["surface_hydrophobicity"], checks=checks)
        view["candidates"][0]["cdr_positions"] = [1, 2, 3]
        specs = OPERATORS["directed_point"]["expand"](
            action("directed_point", count=2), view)
        self.assertEqual(len(specs), 2)
        for spec in specs:
            self.assertEqual(spec["source"], view["candidates"][0]["structure_file"])
            self.assertIn("surface_hydrophobicity", spec["params"]["rules"])
        first_sites = [site[0] for site in specs[0]["params"]["sites"]]
        second_sites = [site[0] for site in specs[1]["params"]["sites"]]
        self.assertEqual(len(first_sites), 1)
        self.assertEqual(len(second_sites), 2)
        mutated = specs[0]["sequence"]
        for position, before, after in specs[0]["params"]["sites"]:
            self.assertEqual(sequence[position - 1], before)
            self.assertEqual(mutated[position - 1], after)
            self.assertIn(before, "AILMVFYW")
            self.assertIn(after, "STNQ")

    def test_interface_hydrophobicity_swaps_cdr_polar_to_hydrophobic(self):
        sequence = list("A" * 120)
        sequence[9], sequence[49] = "S", "T"  # positions 10 and 50, outside the CDR list
        sequence[95], sequence[96] = "T", "N"  # positions 96 and 97, inside the CDR list
        sequence = "".join(sequence)
        checks = {"interface_hydrophobicity": {"value": 30.0, "status": "fail", "op": "ge", "threshold": 45}}
        view = parent_view(sequence=sequence, failed_rules=["interface_hydrophobicity"], checks=checks)
        view["candidates"][0]["cdr_positions"] = [96, 97, 98]
        specs = OPERATORS["directed_point"]["expand"](action("directed_point", count=4), view)
        self.assertEqual(len(specs), 2)
        positions = [site[0] for site in specs[-1]["params"]["sites"]]
        self.assertEqual(positions, [96, 97])
        self.assertEqual(specs[-1]["sequence"][95], "A")  # deterministic pick from sorted HYDROPHOBIC
        self.assertEqual(specs[-1]["sequence"][96], "I")
        self.assertEqual(specs[0]["sequence"][95], "A")
        self.assertEqual(specs[0]["sequence"][96], "N")  # variant 1 leaves the second site alone

    def test_wrong_side_unknown_rule_and_no_eligible_site_yield_nothing(self):
        sequence = "C" * 30 + "STNQ" * 10  # no non-CDR hydrophobic, nothing to swap
        checks = {"surface_hydrophobicity": {"value": 0.9, "status": "fail", "op": "le", "threshold": 0.4}}
        view = parent_view(sequence=sequence, failed_rules=["surface_hydrophobicity"], checks=checks)
        view["candidates"][0]["cdr_positions"] = [1, 2]
        self.assertEqual(OPERATORS["directed_point"]["expand"](action("directed_point"), view), [])
        passing = {"surface_hydrophobicity": {"value": 0.05, "status": "pass", "op": "le", "threshold": 0.4}}
        view["candidates"][0]["checks"] = passing
        self.assertEqual(OPERATORS["directed_point"]["expand"](action("directed_point"), view), [])

    def test_unknown_failed_rule_yields_nothing(self):
        view = parent_view(failed_rules=["clashes"], checks={"clashes": {"value": 5, "op": "lt", "threshold": 1}})
        self.assertEqual(OPERATORS["directed_point"]["expand"](action("directed_point"), view), [])


class ResampleTests(unittest.TestCase):
    def samples(self, parent, *sequences):
        return {"samples": [{"sequence": sequence, "mutations": [], "mpnn_negative_log_likelihood": 1.0}
                            for sequence in sequences]}

    def test_expand_filters_parent_and_known_sequences_and_caps_count(self):
        view = parent_view(sequence="PARENTSEQ", cdr3="GGG")
        results = self.samples(None, "PARENTSEQ", "CHILDONE", "CHILDTWO", "CHILDTHREE")
        specs = OPERATORS["resample_pose_cdr"]["expand"](
            action("resample_pose_cdr", count=2), view, results)
        self.assertEqual([spec["sequence"] for spec in specs], ["CHILDONE", "CHILDTWO"])
        self.assertTrue(all(spec["source"] == view["candidates"][0]["structure_file"] for spec in specs))

    def test_pool_and_history_sequences_are_never_reproposed(self):
        view = parent_view(sequence="PARENTSEQ")
        view["sequences"] = ["PARENTSEQ", "INPOOL"]
        view["history"]["sequences"] = ["INHISTORY"]
        results = self.samples(None, "INPOOL", "INHISTORY", "FRESH")
        specs = OPERATORS["resample_pose_cdr"]["expand"](action("resample_pose_cdr"), view, results)
        self.assertEqual([spec["sequence"] for spec in specs], ["FRESH"])

    def test_require_novel_cdr3_filters_seen_cdr3(self):
        view = parent_view(sequence="AAAAAAAAAAAAAAAGGG", cdr3="GGG")
        view["history"]["cdr3s"] = ["TTT"]
        results = self.samples(None, "AAAAAAAAAAAAAAATTT", "AAAAAAAAAAAAAAACCC")
        action_novel = action("resample_pose_cdr3", count=5, require_novel_cdr3=True)
        specs = OPERATORS["resample_pose_cdr3"]["expand"](action_novel, view, results)
        self.assertEqual([spec["sequence"] for spec in specs], ["AAAAAAAAAAAAAAACCC"])

    def test_tool_call_uses_parent_positions_and_source(self):
        view = parent_view()
        view["candidates"][0]["cdr_positions"] = CDR
        view["candidates"][0]["cdr3_positions"] = CDR3
        call = OPERATORS["resample_pose_cdr"]["tool_call"](
            action("resample_pose_cdr", draws=12, temperature=0.3, seed=7), view)
        self.assertEqual(call["tool"], "sample")
        self.assertEqual(call["arguments"]["positions"], "26-28,51-52,97-99")
        self.assertEqual(call["arguments"]["count"], 12)
        self.assertEqual(call["arguments"]["source"], view["candidates"][0]["structure_file"])
        call3 = OPERATORS["resample_pose_cdr3"]["tool_call"](action("resample_pose_cdr3"), view)
        self.assertEqual(call3["arguments"]["positions"], "97-99")

    def test_seed_bootstrap_call_has_no_source(self):
        view = parent_view()
        view["candidates"] = []
        view["seed"] = {"sequence": "SEEDSEQ", "structure_file": None,
                        "cdr_positions": CDR, "cdr3_positions": CDR3}
        call = OPERATORS["resample_pose_cdr"]["tool_call"](
            {"operator": "resample_pose_cdr", "candidate_id": None, "params": {}}, view)
        self.assertNotIn("source", call["arguments"])


class RegistryTests(unittest.TestCase):
    def test_registry_shape(self):
        self.assertEqual(set(OPERATORS), {"reproduce", "resample_pose_cdr", "resample_pose_cdr3",
                                          "directed_point", "denovo"})
        self.assertTrue(OPERATORS["denovo"]["needs_gpu"])
        self.assertFalse(OPERATORS["reproduce"]["needs_gpu"])
        for entry in OPERATORS.values():
            self.assertTrue(entry["describe"]())

    def test_reproduce_replays_the_sequence_unchanged(self):
        view = parent_view()
        action = {"operator": "reproduce", "candidate_id": None,
                  "params": {"sequence": "HISTORIC", "from_run": "old-run", "count": 1}}
        specs = OPERATORS["reproduce"]["expand"](action, view)
        self.assertEqual(specs, [{"sequence": "HISTORIC", "source": None,
                                  "params": {"from_run": "old-run", "role": "control"}}])

    def test_reproduce_carries_the_historical_pose_when_known(self):
        view = parent_view()
        action = {"operator": "reproduce", "candidate_id": None,
                  "params": {"sequence": "HISTORIC", "from_run": "old-run", "count": 1,
                             "structure": "/data/runs/old-run/workers/task/c1.pdb"}}
        specs = OPERATORS["reproduce"]["expand"](action, view)
        self.assertEqual(specs[0]["structure_path"], "/data/runs/old-run/workers/task/c1.pdb")


if __name__ == "__main__":
    unittest.main()
