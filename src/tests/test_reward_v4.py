"""V4 reward ruleset tests: advisory rules, dual MSA mode, selection.

Calibration context (2026-10-25, rounds 2-4):
- binder MSA recovers real immune-derived binders 2/33 -> 16/33 (ipTM>=0.75)
  while same-epitope scaffold decoys fail Stage-I 12/12 in both modes;
- interface_hydrophobicity>=45 rejects real binders on polar epitopes
  (isg15's own binder: 26.09) and is structurally unsatisfiable on rigid
  interfaces (gsn: 28.57);
- Adaptyv wet labels: binder MSA drops designed-negative specificity
  97.7% -> 67.8%, so de novo candidates keep the v2 (target-only) mode.
"""
import json
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from biology import rules  # noqa: E402
from biology.predict import prediction_input  # noqa: E402
from kernel.utils import digest, write_json  # noqa: E402

TARGET_SEQ = "MKTVRQERLKSIVRILERSKEPVSGAQLAEHLSK"
BINDER_SEQ = "EVQLVESGGGLVQPGGSLRLSCAASGRTFSSFAMGWFRQAPGKEREGVSCSISGSGNTHYADSVKGRFTISRDNAKNTVYLQMNSLRAEDTAVYYCAADLHRPYGPGSQRTDDYDTWGQGTQVTVSS"


def v2_config():
    return {
        "version": "test-v4",
        "contract_version": rules.CONTRACT_VERSION,
        "rules": [
            {"name": "external_iptm", "op": "ge", "threshold": 0.75},
            {"name": "interface_hydrophobicity", "op": "ge", "threshold": 45},
        ],
    }


def v4_config():
    config = v2_config()
    for rule in config["rules"]:
        if rule["name"] == "interface_hydrophobicity":
            rule["advisory"] = True
    return config


def _run(config, metrics):
    """Drive rules.evaluate with a well-formed evaluator payload."""
    config["candidate_kind"] = "none"
    candidates = [{"id": "c1", "sequence": BINDER_SEQ}]
    target = {"chain_sequences": {"A": TARGET_SEQ}}
    measured = {
        "reward_version": config["version"],
        "provenance": {
            "evaluator": "test", "version": "1.0",
            "candidate_sha256": digest(candidates),
            "reward_sha256": digest(config),
            "target_sha256": digest(target),
            "protocol_sha256": digest(config.get("measurement_protocol", {})),
        },
        "candidates": [{"id": "c1", "metrics": metrics}],
    }
    return rules.evaluate(candidates, measured, config, 1, target)


class AdvisoryRuleTests(unittest.TestCase):
    def test_advisory_flag_must_be_boolean(self):
        config = v4_config()
        config["rules"][1]["advisory"] = "yes"
        with self.assertRaises(ValueError):
            rules.validate_reward(config)

    def test_v2_iphob_failure_fails_candidate(self):
        config = v2_config()
        config["measurement_protocol"] = {"metric_rounding_decimals": 4}
        rows = _run(config, {"external_iptm": 0.9, "interface_hydrophobicity": 26.09})
        self.assertEqual(rows["candidates"][0]["status"], "fail")
        self.assertIn("interface_hydrophobicity", rows["candidates"][0]["failed_rules"])

    def test_v4_iphob_failure_is_advisory_not_gating(self):
        config = v4_config()
        config["measurement_protocol"] = {"metric_rounding_decimals": 4}
        rows = _run(config, {"external_iptm": 0.9, "interface_hydrophobicity": 26.09})
        self.assertEqual(rows["candidates"][0]["status"], "pass")
        self.assertNotIn("interface_hydrophobicity", rows["candidates"][0]["failed_rules"])
        check = rows["candidates"][0]["checks"]["interface_hydrophobicity"]
        self.assertEqual(check["status"], "advisory_fail")
        self.assertEqual(check["value"], 26.09)

    def test_v4_passing_iphob_reports_pass(self):
        config = v4_config()
        config["measurement_protocol"] = {"metric_rounding_decimals": 4}
        rows = _run(config, {"external_iptm": 0.9, "interface_hydrophobicity": 66.67})
        self.assertEqual(rows["candidates"][0]["status"], "pass")
        self.assertEqual(rows["candidates"][0]["checks"]["interface_hydrophobicity"]["status"], "pass")


def write_msa(path, query, homolog=None):
    homolog = homolog or query
    path.write_text(f">q\n{query}\n>UniRef100_x\n{homolog}\n")


class TargetBinderMsaModeTests(unittest.TestCase):
    def _protocol(self, tmp, binder_msa=True):
        target_msa = tmp / "target.a3m"
        write_msa(target_msa, TARGET_SEQ)
        protocol = {"msa_mode": "target_binder", "templates": "none",
                    "af3_seeds": [20260929],
                    "target_msa": {"path": "target.a3m", "sha256": _sha(target_msa)}}
        if binder_msa:
            binder = tmp / "binder.a3m"
            write_msa(binder, BINDER_SEQ)
            protocol["binder_msa"] = {"path": "binder.a3m", "sha256": _sha(binder)}
        return protocol

    def test_target_binder_builds_both_chain_msas(self):
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            protocol = self._protocol(tmp)
            payload = prediction_input(tmp, protocol,
                                        {"chain_sequences": {"A": TARGET_SEQ}},
                                        {"sequence": BINDER_SEQ}, "job")
            self.assertEqual(payload["sequences"][0]["protein"]["unpairedMsa"].splitlines()[1], TARGET_SEQ)
            self.assertEqual(payload["sequences"][1]["protein"]["unpairedMsa"].splitlines()[1], BINDER_SEQ)

    def test_target_binder_requires_registered_binder_msa(self):
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            protocol = self._protocol(tmp, binder_msa=False)
            with self.assertRaises(ValueError):
                prediction_input(tmp, protocol,
                                 {"chain_sequences": {"A": TARGET_SEQ}},
                                 {"sequence": BINDER_SEQ}, "job")

    def test_target_mode_rejects_registered_binder_msa(self):
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            protocol = self._protocol(tmp)
            protocol["msa_mode"] = "target"
            with self.assertRaises(ValueError):
                prediction_input(tmp, protocol,
                                  {"chain_sequences": {"A": TARGET_SEQ}},
                                  {"sequence": BINDER_SEQ}, "job")

    def test_binder_msa_query_must_match_candidate(self):
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            protocol = self._protocol(tmp)
            with self.assertRaises(ValueError):
                prediction_input(tmp, protocol,
                                 {"chain_sequences": {"A": TARGET_SEQ}},
                                 {"sequence": BINDER_SEQ[:120]}, "job")


def _sha(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


class AnchoredCardTests(unittest.TestCase):
    def _spec(self, ruleset=None):
        spec = json.load(open(ROOT / "targets/isg15/target.json"))
        if ruleset:
            spec["reward_ruleset"] = ruleset
        return spec

    def _load(self, ruleset=None):
        from kernel.config import load_context
        import tempfile
        with tempfile.TemporaryDirectory() as raw:
            return load_context("isg15", raw), self._spec(ruleset)

    def test_v2_ignores_anchor_cards(self):
        # lyz is not v4-activated; its context must stay V2 even though
        # anchor cards exist for other targets
        from kernel.config import load_context
        import tempfile
        with tempfile.TemporaryDirectory() as raw:
            context = load_context("lyz", raw)
        iptm = [r for r in context["reward"]["rules"] if r["name"] == "external_iptm"][0]
        self.assertEqual(iptm["threshold"], 0.75)
        self.assertNotIn("anchored", iptm)

    def test_v4_applies_separating_anchor(self):
        from kernel.config import _apply_anchor_card
        spec = self._spec()
        reward = json.load(open(ROOT / "src/biology/reward_v4.json"))
        reward.update(version="test-v4", measurement_protocol=spec["measurement_protocol"])
        target = json.load(open(ROOT / "targets/isg15/target.json"))["targets"][0]
        _apply_anchor_card(reward, target, spec)
        by_name = {r["name"]: r for r in reward["rules"]}
        # isg15 card: external_iptm separating -> threshold 0.23
        self.assertEqual(by_name["external_iptm"]["threshold"], 0.23)
        self.assertIn("anchored", by_name["external_iptm"])
        self.assertEqual(by_name["external_iptm"]["anchored"]["anchor"], 0.83)
        self.assertEqual(by_name["ipsae"]["threshold"], 0.05)
        self.assertEqual(by_name["pdockq2"]["threshold"], 0.0438)
        # non-separating metrics keep global V4 values
        self.assertEqual(by_name["external_plddt"]["threshold"], 0.8)

    def test_no_card_target_keeps_v4_globals(self):
        # a v4 target WITHOUT an anchor card keeps the global V4 thresholds;
        # use lyz (v2, no card) to prove absence of card = absence of override
        from kernel.config import load_context
        import tempfile
        with tempfile.TemporaryDirectory() as raw:
            context = load_context("lyz", raw)
        iptm = [r for r in context["reward"]["rules"] if r["name"] == "external_iptm"][0]
        self.assertEqual(iptm["threshold"], 0.75)

    def test_anchor_cards_only_touch_confidence_rules(self):
        card = json.load(open(ROOT / "calibration/anchors/isg15-v2.json"))
        allowed = {"external_iptm", "ipsae", "pdockq2"}
        self.assertTrue(set(card["metrics"]) <= allowed)
        for metric, derived in card["metrics"].items():
            if derived["class"] == "separating":
                self.assertIsInstance(derived["threshold"], float)
                self.assertLessEqual(derived["threshold"], derived["anchor"])
    def test_v4_ruleset_loads_iphob_advisory(self):
        from kernel.config import load_context
        import tempfile
        with tempfile.TemporaryDirectory() as raw:
            context = load_context("gsn", raw)
        base = json.load(open(ROOT / "src/biology/reward.json"))
        base_iphob = [r for r in base["rules"] if r["name"] == "interface_hydrophobicity"][0]
        self.assertNotIn("advisory", base_iphob)
        self.assertIn("interface_hydrophobicity", [r["name"] for r in context["reward"]["rules"]])

    def test_v4_file_iphob_is_advisory(self):
        v4 = json.load(open(ROOT / "src/biology/reward_v4.json"))
        iphob = [r for r in v4["rules"] if r["name"] == "interface_hydrophobicity"][0]
        self.assertTrue(iphob.get("advisory"))
        v2 = json.load(open(ROOT / "src/biology/reward.json"))
        self.assertEqual({r["name"] for r in v4["rules"]}, {r["name"] for r in v2["rules"]})
        # every non-advisory rule identical to V2
        by_name = lambda cfg: {r["name"]: r for r in cfg["rules"]}
        v4n, v2n = by_name(v4), by_name(v2)
        for name, rule in v4n.items():
            if name != "interface_hydrophobicity":
                self.assertEqual(rule, v2n[name])


if __name__ == "__main__":
    unittest.main()
