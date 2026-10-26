"""Join Adaptyv Stage-I + geometry metrics and compare binding-evidence scores.

Read-only calibration helper. For each design it merges the six Stage-I
metrics with the nine geometry metrics, asks `lab.verify` for the family
score, and reports AUC / sensitivity at fixed FPR / top-N precision against
the wet labels. It is deliberately small: the point is to answer one
question, not to build a model zoo.

    assets/envs/biology/bin/python tasks/tools/adaptyv_binding_score.py \
        --geometry-root tasks/outputs/adaptyv-geometry-pilot-20261026
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from lab.verify import binding_evidence  # noqa: E402


def _load(path):
    with open(path) as handle:
        return json.load(handle)


def _auc(scores, labels):
    positives = [score for score, label in zip(scores, labels) if label]
    negatives = [score for score, label in zip(scores, labels) if not label]
    if not positives or not negatives:
        return None
    wins = sum((p > n) + 0.5 * (p == n) for p in positives for n in negatives)
    return wins / (len(positives) * len(negatives))


def _sensitivity_at_fpr(scores, labels, fpr):
    positives = [score for score, label in zip(scores, labels) if label]
    negatives = [score for score, label in zip(scores, labels) if not label]
    if not positives or not negatives:
        return None, None
    threshold = float(np.percentile(negatives, 100 * (1 - fpr)))
    sensitivity = sum(score >= threshold for score in positives) / len(positives)
    return round(float(sensitivity), 3), round(threshold, 4)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry-root", type=Path, required=True)
    parser.add_argument("--stage1-root", type=Path,
                        default=ROOT / "tasks/outputs/adaptyv-stage1-20261018")
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args(argv)

    stage1 = {}
    for path in (args.stage1_root / "no_binder_msa").glob("*/result.json"):
        record = _load(path)
        stage1[record["id"]] = record
    rows = []
    for path in sorted(glob.glob(str(args.geometry_root / "**/no_binder_msa/*/geometry.json"),
                                 recursive=True)):
        geometry = _load(path)
        base = stage1.get(geometry["id"])
        if base is None or base["label"] not in ("true", "false"):
            continue
        metrics = dict(base.get("metrics") or {})
        metrics.update(geometry.get("metrics") or {})
        result = binding_evidence(metrics)
        rows.append({
            "id": geometry["id"],
            "target": geometry.get("panel_target"),
            "label": base["label"] == "true",
            "kd": base.get("kd"),
            "ipsae": metrics.get("ipsae"),
            "af3_family": result["families"]["af3"]["score"],
            "binding_evidence": result["binding_evidence"],
            "band": result["band"],
            "missing": ",".join(result["missing"]),
        })
    if not rows:
        print("no geometry records with wet labels")
        return 1
    labels = [row["label"] for row in rows]
    print(f"designs={len(rows)} positives={sum(labels)} negatives={len(rows) - sum(labels)}")
    for name in ("ipsae", "af3_family", "binding_evidence"):
        scores = [row[name] for row in rows]
        if any(score is None for score in scores):
            print(f"{name}: skipped (missing scores)")
            continue
        print(f"{name:>18}: AUC={_auc(scores, labels):.3f}  "
              f"sens@FPR5%={_sensitivity_at_fpr(scores, labels, 0.05)}  "
              f"sens@FPR10%={_sensitivity_at_fpr(scores, labels, 0.10)}")
    ranked = sorted((row for row in rows if row["binding_evidence"] is not None),
                    key=lambda row: row["binding_evidence"], reverse=True)
    for k in (5, 10):
        if len(ranked) >= k:
            precision = sum(row["label"] for row in ranked[:k]) / k
            print(f"top-{k} precision (binding_evidence) = {precision:.2f} "
                  f"prevalence={sum(labels) / len(labels):.2f}")
    if args.csv:
        with args.csv.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(f"wrote {args.csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
