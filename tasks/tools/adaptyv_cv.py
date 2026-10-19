"""Stratified cross-validation of target-specific Stage I thresholds.

For each target with at least three positives and three negatives, fit a single
metric threshold on training folds and evaluate on held-out folds.  Two rules
are compared: maximize Youden J, and achieve >=90% training sensitivity with
maximum specificity.  The second is the pre-registered sensitivity-first rule.
"""
import argparse
import json
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
METRICS = {"ipsae": "ge", "external_iptm": "ge", "external_ptm": "ge",
           "external_plddt": "ge", "pdockq2": "ge", "external_pae": "lt"}


def load(path):
    rows = defaultdict(list)
    for result_path in sorted(Path(path).glob("*/result.json")):
        result = json.loads(result_path.read_text())
        rows[result["adaptyv_target"]].append(result)
    return rows


def folds(rows, k, seed):
    positives = [r for r in rows if r["label"] == "true"]
    negatives = [r for r in rows if r["label"] == "false"]
    rng = random.Random(seed)
    rng.shuffle(positives)
    rng.shuffle(negatives)
    assignment = [i % k for i in range(len(positives) + len(negatives))]
    return [([p for i, p in enumerate(positives) if assignment[i] != fold] +
             [n for i, n in enumerate(negatives, len(positives)) if assignment[i] != fold],
             [p for i, p in enumerate(positives) if assignment[i] == fold] +
             [n for i, n in enumerate(negatives, len(positives)) if assignment[i] == fold])
            for fold in range(k)]


def rate(rows, metric, threshold, direction, positive):
    hits = 0
    for row in rows:
        value = row["metrics"].get(metric)
        if value is None:
            continue
        passed = value >= threshold if direction == "ge" else value < threshold
        if passed == positive:
            hits += 1
    total = sum(1 for row in rows if row["metrics"].get(metric) is not None)
    return hits / total if total else 0.0


def best_threshold(train, metric, direction, objective):
    values = sorted({row["metrics"][metric] for row in train if row["metrics"].get(metric) is not None})
    # Candidate cut-points between observed values, plus the extremes.
    candidates = values + [values[0] - 1e-6, values[-1] + 1e-6]
    best = (None, -1.0, 0.0, 0.0)
    for threshold in candidates:
        sensitivity = rate(train, metric, threshold, direction, True)
        specificity = rate(train, metric, threshold, direction, False)
        score = sensitivity + specificity - 1 if objective == "youden" else (specificity if sensitivity >= 0.9 else -1)
        if score > best[1]:
            best = (threshold, score, sensitivity, specificity)
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--arm", required=True)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--repeats", type=int, default=20)
    args = parser.parse_args()
    root = args.results if args.results.is_absolute() else ROOT / args.results
    by_target = load(root / args.arm)
    print(f"arm={args.arm}")
    for target, target_rows in sorted(by_target.items()):
        positives = sum(1 for r in target_rows if r["label"] == "true")
        negatives = sum(1 for r in target_rows if r["label"] == "false")
        if positives < 3 or negatives < 3:
            continue
        print(f"\n{target}: pos={positives} neg={negatives}")
        for metric, direction in METRICS.items():
            for objective in ("youden", "sens90"):
                sens, spec = [], []
                for repeat in range(args.repeats):
                    for train, test in folds(target_rows, args.folds, 20261018 + repeat):
                        threshold, score, _, _ = best_threshold(train, metric, direction, objective)
                        if threshold is None:
                            continue
                        sens.append(rate(test, metric, threshold, direction, True))
                        spec.append(rate(test, metric, threshold, direction, False))
                if sens:
                    print(f"  {metric:15s} {objective:6s} sensitivity={statistics.mean(sens):.3f} "
                          f"specificity={statistics.mean(spec):.3f} (sd {statistics.pstdev(sens):.3f}/{statistics.pstdev(spec):.3f})")


if __name__ == "__main__":
    raise SystemExit(main())
