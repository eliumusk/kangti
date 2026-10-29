"""Per-target, per-family ranking report for the Adaptyv calibration panel.

Phase 1 of the reward screen. It merges Stage-I and geometry metrics, ranks
candidates *within each target* (so cross-target scale cannot leak into the
comparison), and asks the only question that matters for an agent search
signal:

    within a target, do positives rank above negatives?

Three families are reported separately (AF3 / physical / epitope), plus the
individual features, top-k precision, and a pooled sign test. It is read-only
and writes a CSV plus a markdown report.

    assets/envs/biology/bin/python scripts/adaptyv_family_report.py \
        --geometry-root runs/archive/studies/adaptyv-geometry-full-20261027
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
from pathlib import Path
import random
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

FAMILIES = {
    "af3": [("ipsae", True), ("external_iptm", True),
            ("pdockq2", True), ("external_pae", False)],
    "physical": [("interface_shape_comp", True), ("interface_hbonds", True)],
    "epitope": [("percent_interface_cdr", True),
                ("cdr3_hotspot_contacts", True),
                ("binder_near_hotspot", True)],
}
# Pre-registered decision gate (do not tune after seeing the table).
STABLE_MEAN = 0.65
STABLE_CI_LOW = 0.55
STABLE_TARGETS = 6
REVERSED_TARGETS = 5


def _load(path):
    with open(path) as handle:
        return json.load(handle)


def _percentile(value, peers, higher_better):
    """Fraction of peers this value beats, ties at 0.5, excluding itself."""
    if not peers:
        return None
    wins = 0.0
    for peer in peers:
        if peer == value:
            wins += 0.5
        elif (peer < value) == higher_better:
            wins += 1.0
    return wins / len(peers)


def _auc_against_negatives(positive, negatives):
    if not negatives:
        return None
    wins = 0.0
    for negative in negatives:
        if positive == negative:
            wins += 0.5
        elif positive > negative:
            wins += 1.0
    return wins / len(negatives)


def load_rows(geometry_roots, stage1_roots):
    stage1 = {}
    for stage1_root in stage1_roots:
        for path in (stage1_root / "no_binder_msa").glob("*/result.json"):
            record = _load(path)
            stage1[record["id"]] = record
    rows, seen = [], set()
    for geometry_root in geometry_roots:
        for path in glob.glob(str(geometry_root / "**/no_binder_msa/*/geometry.json"),
                              recursive=True):
            geometry = _load(path)
            if geometry["id"] in seen:
                continue
            base = stage1.get(geometry["id"])
            if base is None or base["label"] not in ("true", "false"):
                continue
            seen.add(geometry["id"])
            metrics = dict(base.get("metrics") or {})
            metrics.update(geometry.get("metrics") or {})
            rows.append({"id": geometry["id"], "target": geometry["panel_target"],
                         "positive": base["label"] == "true", "metrics": metrics})
    return rows


def _metric_value(row, feature):
    value = row["metrics"].get(feature)
    if value is None:
        return None
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    return float(value)


def score_families(rows):
    by_target = {}
    for row in rows:
        by_target.setdefault(row["target"], []).append(row)
    for group in by_target.values():
        for family, features in FAMILIES.items():
            for row in group:
                parts = []
                for feature, higher_better in features:
                    value = _metric_value(row, feature)
                    if value is None:
                        continue
                    peers = [peer for item in group if item is not row
                             for peer in [_metric_value(item, feature)]
                             if peer is not None]
                    pct = _percentile(value, peers, higher_better)
                    if pct is not None:
                        parts.append(pct)
                row[family] = statistics.mean(parts) if parts else None
    return by_target


def _bootstrap(values, trials=2000, seed=20261027):
    if len(values) < 2:
        return (values[0], values[0]) if values else (None, None)
    rng = random.Random(seed)
    means = []
    for _ in range(trials):
        sample = [rng.choice(values) for _ in values]
        means.append(sum(sample) / len(sample))
    means.sort()
    return means[int(0.025 * trials)], means[int(0.975 * trials) - 1]


def _sign_test(wins, total):
    if not total:
        return None
    tail = sum(math.comb(total, k) for k in range(min(wins, total - wins) + 1))
    return min(1.0, 2 * tail / (2 ** total))


def report(rows, top_k=3):
    by_target = score_families(rows)
    positive_targets = sum(1 for group in by_target.values()
                           if any(row["positive"] for row in group))
    stable_targets = max(STABLE_TARGETS, math.ceil(0.75 * positive_targets))
    reversed_targets = max(REVERSED_TARGETS, math.ceil(0.6 * positive_targets))
    lines = [f"# Adaptyv 目标内排序（Phase 1：{positive_targets} 个有正例靶点）", ""]
    lines.append("预注册判据：stable = pooled mean ≥0.65 且 CI 下限 >0.55 且 "
                 f"≥{stable_targets}/{positive_targets} 靶点方向 >0.5；"
                 f"reversed = pooled ≤0.5 或 "
                 f"≥{reversed_targets}/{positive_targets} 靶点 <0.5；其余为 ambiguous。")
    lines.append("")
    lines.append("## 逐靶点")
    lines.append("")
    lines.append("| 靶点 | pos | neg | family | AUC(pos vs neg) | mean pos pct | "
                 f"top-{top_k} precision | 方向 |")
    lines.append("|---|---:|---:|---|---:|---:|---:|---|")
    per_target = {}
    for target in sorted(by_target):
        group = by_target[target]
        positives = [row for row in group if row["positive"]]
        negatives = [row for row in group if not row["positive"]]
        per_target[target] = {}
        for family in FAMILIES:
            positive_scores = [row[family] for row in positives if row[family] is not None]
            negative_scores = [row[family] for row in negatives if row[family] is not None]
            if not positive_scores or not negative_scores:
                lines.append(f"| `{target}` | {len(positives)} | {len(negatives)} | "
                             f"{family} | — | — | — | insufficient |")
                continue
            contributions = [_auc_against_negatives(score, negative_scores)
                             for score in positive_scores]
            auc = statistics.mean(contributions)
            mean_pct = statistics.mean(
                [_percentile(score, negative_scores, True) for score in positive_scores])
            ranked = sorted(group, key=lambda row: (row[family] is not None, row[family]),
                            reverse=True)[:top_k]
            precision = sum(row["positive"] for row in ranked) / len(ranked)
            direction = "positive" if auc > 0.5 else ("negative" if auc < 0.5 else "flat")
            per_target[target][family] = {
                "auc": auc, "mean_pct": mean_pct, "precision": precision,
                "positives": len(positives), "negatives": len(negatives),
            }
            lines.append(f"| `{target}` | {len(positives)} | {len(negatives)} | "
                         f"{family} | {auc:.3f} | {mean_pct:.3f} | "
                         f"{precision:.2f} | {direction} |")
    lines.append("")
    lines.append(f"## {positive_targets} 靶点 sign consistency / pooled")
    lines.append("")
    lines.append("| family | positives | pooled mean pos pct | 95% CI | "
                 "positives >0.5 | sign p | targets >0.5 | verdict |")
    lines.append("|---|---:|---:|---|---:|---:|---:|---|")
    summary = {}
    for family in FAMILIES:
        contributions, pcts, target_directions = [], [], []
        for target, group in by_target.items():
            positives = [row for row in group if row["positive"] and row[family] is not None]
            negatives = [row[family] for row in group
                         if not row["positive"] and row[family] is not None]
            if not positives or not negatives:
                continue
            for row in positives:
                contributions.append(_auc_against_negatives(row[family], negatives))
                pcts.append(_percentile(row[family], negatives, True))
            target_directions.append(statistics.mean(
                [_auc_against_negatives(row[family], negatives) for row in positives]))
        mean_pct = statistics.mean(pcts) if pcts else None
        low, high = _bootstrap(pcts) if pcts else (None, None)
        wins = sum(1 for value in contributions if value > 0.5)
        p_value = _sign_test(wins, len(contributions))
        target_wins = sum(1 for value in target_directions if value > 0.5)
        if mean_pct is None:
            summary[family] = {"mean_pct": None, "ci": (None, None),
                               "positives": 0, "wins": 0, "p": None,
                               "targets": len(target_directions),
                               "target_wins": 0, "verdict": "insufficient"}
            lines.append(f"| {family} | 0 | — | — | 0/0 | — | "
                         f"{target_wins}/{len(target_directions)} | "
                         f"**insufficient** |")
            continue
        if (mean_pct >= STABLE_MEAN and low is not None and low > STABLE_CI_LOW
                and target_wins >= stable_targets):
            verdict = "stable"
        elif mean_pct <= 0.5 or (len(target_directions) >= positive_targets
                                 and len(target_directions) - target_wins >= reversed_targets):
            verdict = "reversed"
        else:
            verdict = "ambiguous"
        summary[family] = {"mean_pct": mean_pct, "ci": (low, high),
                           "positives": len(contributions), "wins": wins,
                           "p": p_value, "targets": len(target_directions),
                           "target_wins": target_wins, "verdict": verdict}
        lines.append(f"| {family} | {len(contributions)} | "
                     f"{mean_pct:.3f} | [{low:.3f}, {high:.3f}] | "
                     f"{wins}/{len(contributions)} | {p_value:.3f} | "
                     f"{target_wins}/{len(target_directions)} | **{verdict}** |")
    lines.append("")
    lines.append("## 单特征（same within-target percentile）")
    lines.append("")
    lines.append("| feature | pooled mean pos pct | n |")
    lines.append("|---|---:|---:|")
    feature_values = {}
    for family, features in FAMILIES.items():
        for feature, higher_better in features:
            values = []
            for target, group in by_target.items():
                negatives = [item["metrics"].get(feature) for item in group
                             if not item["positive"] and item["metrics"].get(feature) is not None]
                if not negatives:
                    continue
                negatives = [1.0 if value is True else 0.0 if value is False
                             else float(value) for value in negatives]
                for item in group:
                    if not item["positive"] or item["metrics"].get(feature) is None:
                        continue
                    value = item["metrics"][feature]
                    value = 1.0 if value is True else 0.0 if value is False else float(value)
                    pct = _percentile(value, negatives, higher_better)
                    if pct is not None:
                        values.append(pct)
            if values:
                feature_values[feature] = values
                lines.append(f"| `{feature}` | {statistics.mean(values):.3f} | "
                             f"{len(values)} |")
    return "\n".join(lines), summary, per_target, feature_values


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry-root", type=Path, action="append",
                        help="repeatable; defaults to the pilot and full roots")
    parser.add_argument("--stage1-root", type=Path, action="append",
                        help="repeatable; defaults to the 8-target and held-out 3-target roots")
    parser.add_argument("--report", type=Path,
                        default=ROOT / "docs/reports/adaptyv-family-report-20261027.md")
    parser.add_argument("--csv", type=Path,
                        default=ROOT / "runs/archive/studies/adaptyv-family-report-20261027.csv")
    parser.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args(argv)
    roots = args.geometry_root or [
        ROOT / "runs/archive/studies/adaptyv-geometry-pilot-20261026",
        ROOT / "runs/archive/studies/adaptyv-geometry-full-20261027",
    ]
    stage1_roots = args.stage1_root or [
        ROOT / "runs/archive/studies/adaptyv-stage1-20261018",
        ROOT / "runs/archive/studies/adaptyv-stage1-heldout3-20261027",
    ]
    rows = load_rows(roots, stage1_roots)
    if not rows:
        print("no geometry rows")
        return 1
    text, summary, per_target, feature_values = report(rows, top_k=args.top_k)
    args.report.write_text(text + "\n")
    with args.csv.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["target", "family", "positives", "negatives", "auc",
                         "mean_pct", f"top{args.top_k}_precision"])
        for target, families in per_target.items():
            for family, values in families.items():
                writer.writerow([target, family, values["positives"],
                                 values["negatives"], round(values["auc"], 4),
                                 round(values["mean_pct"], 4),
                                 round(values["precision"], 4)])
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
