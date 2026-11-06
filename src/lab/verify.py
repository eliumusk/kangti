"""Read-only binding-evidence second opinion over an existing evaluation.

V4's fifteen-rule verdict stays the only gate. This projection answers a
different question the agent can use while deciding where to spend the next
experiment: given the metrics already measured, how strong is the binding
evidence, and which family is weak?

It deliberately has three families, not fifteen independent terms:

- AF3 family: interface confidence from one prediction (ipSAE, ipTM,
  pDockQ2, interface PAE). These are correlated; they are aggregated once.
- physical family: interface shape and hydrogen bonds. Closer to interface
  chemistry, still conditioned on the predicted pose.
- epitope family: whether the interface sits on the intended paratope and
  touches the requested hotspot.

Pose stability, overall pLDDT, multi-model vote counts and hydrophobicity
gates were considered and rejected; the reasons are in
`docs/reward-rejected-indicators.md`. This module must not grow them back.

The output is advisory: `binding_evidence` + `band` + per-family breakdown.
It never writes to the journal and never changes a verdict.
"""
from __future__ import annotations

from pathlib import Path

from settings import ROOT
from utils import read_json

CONFIG_PATH = ROOT / "src" / "biology" / "binding_evidence_v1.json"


def _scale(value, anchors):
    low, high = anchors
    if high == low:
        return 0.0
    if low < high:
        return min(1.0, max(0.0, (value - low) / (high - low)))
    return min(1.0, max(0.0, (low - value) / (low - high)))


def binding_evidence(metrics: dict, config: dict | None = None) -> dict:
    """Aggregate measured metrics into one advisory score and its families."""
    config = config or read_json(CONFIG_PATH)
    families, missing = {}, []
    for name, family in config["families"].items():
        weighted, total = 0.0, 0.0
        for feature, weight in family["features"].items():
            raw = metrics.get(feature)
            if raw is None:
                missing.append(feature)
                continue
            if isinstance(raw, bool):
                scaled = 1.0 if raw else 0.0
            else:
                scaled = _scale(float(raw), config["anchors"][feature])
            weighted += scaled * weight
            total += weight
        families[name] = {
            "score": round(weighted / total, 3) if total else None,
            "weight": family["weight"],
        }
    available = [(item["score"], item["weight"]) for item in families.values()
                 if item["score"] is not None]
    score = (round(sum(value * weight for value, weight in available)
                   / sum(weight for _, weight in available), 3)
             if available else None)
    if score is None or families["af3"]["score"] is None:
        # AF3 is the primary evidence family; without it the other families
        # cannot carry a binding claim, and a number would be a silent default.
        score = None
        band = "insufficient"
    elif score >= config["bands"]["strong"]:
        band = "strong"
    elif score >= config["bands"]["medium"]:
        band = "medium"
    else:
        band = "weak"
    return {
        "binding_evidence": score,
        "band": band,
        "families": families,
        "missing": sorted(set(missing)),
        "config_version": config["version"],
        "note": "advisory only; the V4 evaluation verdict is the gate",
    }


def verify_candidate(root, candidate_id: str, config: dict | None = None) -> dict:
    """Score the latest completed evaluation of one registered candidate."""
    from .lab import Lab

    lab = Lab.open(Path(root))
    if candidate_id not in lab.memory.candidates:
        raise ValueError(f"unknown candidate: {candidate_id}")
    completed = [evaluation for evaluation in
                 lab.memory.evaluations_for(candidate_id=candidate_id)
                 if evaluation.status == "completed"]
    if not completed:
        raise ValueError(f"candidate has no completed evaluation: {candidate_id}")
    evaluation = max(completed, key=lambda item: (item.completed_at or "", item.id))
    metrics = {name: check.get("value")
               for name, check in (evaluation.checks or {}).items()
               if isinstance(check, dict) and check.get("value") is not None}
    result = binding_evidence(metrics, config)
    result.update(candidate=candidate_id, evaluation=evaluation.id,
                  verdict=evaluation.verdict)
    return result
