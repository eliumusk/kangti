"""Analyze Adaptyv Stage I results against wet-lab binding labels.

Reports discrimination (AUC), V2/candidate-V3 rule performance, per-target
breakdown, and top-N enrichment.  Thresholds are evaluated as pre-registered
candidates; the tool does not silently pick a threshold from the same data.
"""
import argparse
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from biology import rules  # noqa: E402

METRICS = {
    "ipsae": "ge",
    "external_iptm": "ge",
    "external_ptm": "ge",
    "external_plddt": "ge",
    "pdockq2": "ge",
    "external_pae": "lt",
}
V2 = {
    "pdockq2": 0.23,
    "external_plddt": 0.8,
    "external_iptm": 0.75,
    "external_ptm": 0.8,
    "external_pae": 8.0,
    "ipsae": 0.6,
}
V3_CANDIDATES = {
    "v2": dict(V2),
    "ipsae_only": {"ipsae": 0.6},
    "interface": {"ipsae": 0.6, "external_iptm": 0.75},
    "interface_relaxed": {"ipsae": 0.5, "external_iptm": 0.6},
    "interface_pae": {"ipsae": 0.6, "external_iptm": 0.6, "external_pae": 10.0},
    "interface_plddt": {"ipsae": 0.5, "external_iptm": 0.6, "external_plddt": 0.7},
    "iptm_only": {"external_iptm": 0.6},
    "af3_bare": {"external_ptm": 0.8, "external_iptm": 0.75, "external_pae": 8.0, "external_plddt": 0.8},
}


def wilson(successes, total, z=1.96):
    if total == 0:
        return (0.0, 0.0)
    p = successes / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return (max(0.0, center - half), min(1.0, center + half))


def auc(values, labels, direction="ge"):
    if direction == "lt":
        values = [None if value is None else -value for value in values]
    pairs = [(value, label) for value, label in zip(values, labels) if value is not None]
    positives = [value for value, label in pairs if label]
    negatives = [value for value, label in pairs if not label]
    if not positives or not negatives:
        return None
    wins = 0.0
    for positive in positives:
        for negative in negatives:
            wins += 1.0 if positive > negative else 0.5 if positive == negative else 0.0
    return wins / (len(positives) * len(negatives))


def bootstrap_auc(values, labels, direction="ge", samples=2000, seed=20261018):
    if direction == "lt":
        values = [None if value is None else -value for value in values]
    rng = random.Random(seed)
    pairs = list(zip(values, labels))
    estimates = []
    for _ in range(samples):
        draw = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        estimate = auc([value for value, _ in draw], [label for _, label in draw])
        if estimate is not None:
            estimates.append(estimate)
    estimates.sort()
    if not estimates:
        return (None, None)
    return (estimates[int(0.025 * len(estimates))], estimates[int(0.975 * len(estimates)) - 1])


def passes_all(metrics, thresholds):
    for name, threshold in thresholds.items():
        value = metrics.get(name)
        if value is None:
            return False
        if METRICS[name] == "ge" and not value >= threshold:
            return False
        if METRICS[name] == "lt" and not value < threshold:
            return False
    return True


def load_results(path):
    results = []
    for result_path in sorted(Path(path).glob("*/*/result.json")):
        result = json.loads(result_path.read_text())
        if "metrics" in result:
            results.append(result)
    return results


def summarize_arm(results, arm):
    rows = [r for r in results if r["arm"] == arm and r["label"] in ("true", "false")]
    positives = [r for r in rows if r["label"] == "true"]
    negatives = [r for r in rows if r["label"] == "false"]
    lines = [f"### arm `{arm}`", "", f"Positive={len(positives)}, negative={len(negatives)}", ""]
    lines += ["| metric | AUC | 95% bootstrap CI | direction |", "|---|---:|---|---|"]
    for name in METRICS:
        values = [r["metrics"].get(name) for r in rows]
        labels = [r["label"] == "true" for r in rows]
        estimate = auc(values, labels, METRICS[name])
        low, high = bootstrap_auc(values, labels, METRICS[name])
        direction = "higher" if METRICS[name] == "ge" else "lower"
        lines.append(f"| `{name}` | {estimate:.3f} | {low:.3f}–{high:.3f} | {direction} |" if estimate is not None else f"| `{name}` | — | — | {direction} |")
    lines += ["", "| rule set | TP | FN | TN | FP | sensitivity (95% CI) | specificity (95% CI) |", "|---|---:|---:|---:|---:|---|---|"]
    for name, thresholds in V3_CANDIDATES.items():
        tp = sum(1 for r in positives if passes_all(r["metrics"], thresholds))
        fn = len(positives) - tp
        tn = sum(1 for r in negatives if not passes_all(r["metrics"], thresholds))
        fp = len(negatives) - tn
        sensitivity = tp / len(positives) if positives else 0.0
        specificity = tn / len(negatives) if negatives else 0.0
        sl, sh = wilson(tp, len(positives))
        pl, ph = wilson(tn, len(negatives))
        lines.append(f"| `{name}` | {tp} | {fn} | {tn} | {fp} | {sensitivity:.3f} ({sl:.3f}–{sh:.3f}) | {specificity:.3f} ({pl:.3f}–{ph:.3f}) |")
    lines += ["", "Top-N by ipSAE:", "",
              "Negative pass rate is the `ipsae>=0.6` pass rate among wet-lab negatives; "
              "prevalence lift uses the overall positive fraction.", "",
              "| N | hits | precision | recall | lift vs prevalence | lift vs negative ipsae pass rate |",
              "|---:|---:|---:|---:|---:|---:|"]
    ranked = sorted(rows, key=lambda r: r["metrics"].get("ipsae") or -1, reverse=True)
    negative_pass_rate = (sum(1 for r in negatives if passes_all(r["metrics"], {"ipsae": 0.6})) / len(negatives)
                          if negatives else 0.0)
    prevalence = len(positives) / len(rows) if rows else 0.0
    for n in (5, 10, 20, max(1, len(rows) // 4)):
        top = ranked[:n]
        hits = sum(1 for r in top if r["label"] == "true")
        precision = hits / len(top) if top else 0.0
        recall = hits / len(positives) if positives else 0.0
        prevalence_lift = precision / prevalence if prevalence else None
        negative_lift = precision / negative_pass_rate if negative_pass_rate else None
        if prevalence_lift is None or negative_lift is None:
            lines.append(f"| {n} | {hits} | {precision:.3f} | {recall:.3f} | — | — |")
        else:
            lines.append(f"| {n} | {hits} | {precision:.3f} | {recall:.3f} | {prevalence_lift:.2f}x | {negative_lift:.2f}x |")
    lines += ["", "Per target:", "",
              "`best metric`/`AUC` uses the best single Stage I metric on that target. "
              "`sens@spec>=.9` and `spec@sens>=.9` are the best achievable operating points; "
              "both must be >=.9 for the pre-registered 90/90 line.", "",
              "| target | pos | neg | best metric | AUC | best Youden threshold | sens@spec>=.9 | spec@sens>=.9 | V2 TP | V2 TN |",
              "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
    by_target = defaultdict(list)
    for result in rows:
        by_target[result["adaptyv_target"]].append(result)
    for target, target_rows in sorted(by_target.items()):
        target_pos = [r for r in target_rows if r["label"] == "true"]
        target_neg = [r for r in target_rows if r["label"] == "false"]
        best = (None, None, None, None, None)
        for name, direction in METRICS.items():
            values = [r["metrics"].get(name) for r in target_rows]
            labels = [r["label"] == "true" for r in target_rows]
            estimate = auc(values, labels, direction)
            if estimate is None:
                continue
            if best[1] is None or estimate > best[1]:
                pairs = sorted(((value, label) for value, label in zip(values, labels) if value is not None),
                               key=lambda item: item[0], reverse=(direction == "ge"))
                best = (name, estimate, pairs, direction, None)
        if best[0] is None:
            lines.append(f"| `{target}` | {len(target_pos)} | {len(target_neg)} | — | — | — | — | — | 0 | 0 |")
            continue
        name, estimate, pairs, direction, _ = best
        thresholds = sorted({value for value, _ in pairs})
        best_j, best_threshold = -1.0, None
        sens_at_spec90, spec_at_sens90 = 0.0, 0.0
        for threshold in thresholds:
            tp = sum(1 for value, label in pairs if label and ((value >= threshold) if direction == "ge" else (value <= threshold)))
            tn = sum(1 for value, label in pairs if not label and ((value < threshold) if direction == "ge" else (value > threshold)))
            sensitivity = tp / len(target_pos) if target_pos else 0.0
            specificity = tn / len(target_neg) if target_neg else 0.0
            j = sensitivity + specificity - 1
            if j > best_j:
                best_j, best_threshold = j, threshold
            if specificity >= 0.9:
                sens_at_spec90 = max(sens_at_spec90, sensitivity)
            if sensitivity >= 0.9:
                spec_at_sens90 = max(spec_at_sens90, specificity)
        v2_tp = sum(1 for r in target_pos if passes_all(r["metrics"], V3_CANDIDATES["v2"]))
        v2_tn = sum(1 for r in target_neg if not passes_all(r["metrics"], V3_CANDIDATES["v2"]))
        lines.append(f"| `{target}` | {len(target_pos)} | {len(target_neg)} | `{name}` | {estimate:.3f} | "
                     f"{best_threshold:.3f} | {sens_at_spec90:.3f} | {spec_at_sens90:.3f} | {v2_tp} | {v2_tn} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--arms", nargs="+", default=None)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.results if args.results.is_absolute() else ROOT / args.results
    results = load_results(root)
    arms = args.arms or sorted({r["arm"] for r in results})
    sections = ["# Adaptyv calibration analysis", ""]
    for arm in arms:
        sections.append(summarize_arm(results, arm))
    text = "\n".join(sections)
    if args.output:
        output = args.output if args.output.is_absolute() else ROOT / args.output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text)
        print(f"Wrote {output}")
    else:
        print(text)


if __name__ == "__main__":
    raise SystemExit(main())
