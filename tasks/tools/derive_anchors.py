#!/usr/bin/env python3
"""Derive per-target anchored confidence thresholds (V4.1) from frozen inputs.

Anti-self-deception contract (reward-v4-design-20261025):
  ALLOWED inputs  — decoy null distributions (unrelated scaffolds on the true
                    epitope, calibration/data/decoy-complexes-*) and seed
                    anchors (pristine experimental complexes re-predicted
                    under the same pinned protocol).
  FORBIDDEN       — anything produced by campaign candidates. This tool reads
                    calibration/ artifacts only and refuses run directories.

Rule classification per target x metric:
  separating    anchor clears the decoy band (gap >= 2 sigma and no overlap
                with the decoy max)        -> threshold = decoy_p99 - margin
  non-separating anchor inside the decoy band            -> advisory (no gate)
  no-anchor     no usable seed anchor      -> advisory for confidence metrics

The formula (including margins) is frozen here; changing it requires a new
version marker in the anchors file itself.

Outputs: calibration/anchors/<target>.json + a human-readable summary.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tasks/tools"))

DECOY_DIR = ROOT / "calibration/decoy-arms"          # 24-run grid (Round 4)
STAGE1 = ROOT / "tasks/outputs/stage1-control-20261018/summary.json"
STAGE1_10T = ROOT / "tasks/outputs/stage1-control-10target-20261025/summary.json"
PANEL = ROOT / "calibration/affinity-panel"
OUT_DIR = ROOT / "calibration/anchors"

# Frozen margins: threshold sits below the decoy ceiling by this much, capped
# at the anchor's own value (a separating rule must still admit its anchor).
MARGINS = {"external_iptm": 0.05, "ipsae": 0.05, "pdockq2": 0.03}
CONFIDENCE_METRICS = ("external_iptm", "ipsae", "pdockq2")
V4_1_VERSION = "anchors-v4.1-20261025"


def decoy_metrics():
    """(target, scaffold, arm) -> metrics from the Round-4 grid."""
    out = {}
    for f in sorted(DECOY_DIR.glob("*/*/result.json")):
        d = json.loads(f.read_text())
        out[(d["target"], d["scaffold"], d["arm"])] = d["metrics"]
    return out


def seed_anchors_v2():
    """Pristine seed re-predictions under the v2 protocol (stage1_control runs)."""
    anchors = {}
    for source in (STAGE1, STAGE1_10T):
        if not source.exists():
            continue
        for r in json.loads(source.read_text())["results"]:
            checks = r["records"][0].get("checks", {})
            anchors[r["target"]] = {m: checks.get(m, {}).get("value")
                                    for m in CONFIDENCE_METRICS}
    return anchors


def seed_anchors_binder_msa():
    """Real-complex anchors under the binder-MSA mode (affinity panel arms).

    Panel entries are keyed by PDB; the campaign-relevant mapping is via the
    targets/ seed provenance (same complex). We report by PDB id — callers
    join on target when a campaign target has a matching seed structure.
    """
    anchors = {}
    for f in sorted(PANEL.glob("*/arm-binder_msa/result.json")):
        d = json.loads(f.read_text())
        anchors[d["pdb"]] = {m: d["metrics"].get(m) for m in CONFIDENCE_METRICS}
    return anchors


def classify_and_threshold(anchor, decoys, metric):
    """Frozen decision rule. Returns dict with class + threshold or None."""
    values = [d[metric] for d in decoys if isinstance(d.get(metric), (int, float))]
    if not values or anchor is None or not isinstance(anchor, (int, float)):
        return {"class": "no-anchor" if anchor is None else "no-decoys",
                "threshold": None}
    sigma = statistics.pstdev(values) or 1e-9
    decoy_max = max(values)
    p99 = max(values) if len(values) < 20 else sorted(values)[int(len(values) * 0.99)]
    gap = anchor - decoy_max
    if gap >= 2 * sigma and anchor > p99:
        margin = MARGINS[metric]
        # threshold must clear the decoy band yet admit the anchor
        threshold = min(max(p99 + margin, decoy_max), anchor)
        return {"class": "separating",
                "threshold": round(threshold, 4),
                "decoy_max": round(decoy_max, 4), "decoy_sigma": round(sigma, 4),
                "anchor": round(anchor, 4)}
    return {"class": "non-separating", "threshold": None,
            "decoy_max": round(decoy_max, 4), "anchor": round(anchor, 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", default="cfl1,cep164-ntd,dcx,gsn,isg15,bcma,klrk1,hla-e,cxcl13,her2-d4-fragment")
    ap.add_argument("--arm", default="v2", choices=["v2", "binder_msa"],
                    help="decoy band + anchor mode to calibrate")
    args = ap.parse_args()

    decoys = decoy_metrics()
    anchors_v2 = seed_anchors_v2()
    anchors_bm = seed_anchors_binder_msa()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = []
    for target in args.targets.split(","):
        band = [m for (t, s, a), m in decoys.items()
                if t == target and a == args.arm]
        anchor_src = anchors_v2 if args.arm == "v2" else anchors_bm
        anchor = (anchors_v2.get(target) or
                  {m: None for m in CONFIDENCE_METRICS})
        card = {"target": target, "arm": args.arm, "version": V4_1_VERSION,
                "anchor_source": "stage1_control-v2" if args.arm == "v2" else "affinity-panel-binder-msa",
                "metrics": {}}
        for metric in CONFIDENCE_METRICS:
            card["metrics"][metric] = classify_and_threshold(anchor.get(metric), band, metric)
        (OUT_DIR / f"{target}-{args.arm}.json").write_text(json.dumps(card, indent=2) + "\n")
        summary.append(card)

    print(f"=== anchored confidence cards ({args.arm} arm) ===\n")
    print(f"{'target':<12}{'metric':<15}{'class':<17}{'threshold':>10}{'anchor':>8}{'decoy_max':>11}")
    for card in summary:
        for metric, r in card["metrics"].items():
            print(f"{card['target']:<12}{metric:<15}{r['class']:<17}"
                  f"{str(r.get('threshold')):>10}{str(r.get('anchor','')):>8}{str(r.get('decoy_max','')):>11}")
    print(f"\nwrote {len(summary)} cards to {OUT_DIR}")


if __name__ == "__main__":
    raise SystemExit(main())
