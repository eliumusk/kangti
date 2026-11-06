"""Exploratory replay of fast AF3 metrics on existing structural and wet-lab panels."""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from biology.v5_prefilter import METRIC_NAMES
from utils import file_hash, now, read_json, write_json
GRID = {
    "ipsae": [0, 0.01, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7],
    "pdockq2": [0, 0.01, 0.02, 0.05, 0.1, 0.23, 0.49],
    "external_iptm": [0, 0.1, 0.2, 0.3, 0.5, 0.6, 0.65, 0.75],
    "external_ptm": [0, 0.5, 0.6, 0.7, 0.8],
    "external_plddt": [0, 0.5, 0.6, 0.7, 0.8],
    "external_pae": [8, 10, 12, 15, 20, 30],
}


def wilson(successes, total):
    if not total:
        return None
    z, p = 1.959963984540054, successes / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return [center - half, center + half]


def source_record(path, relative):
    return {"path": relative, "sha256": file_hash(ROOT / relative)}


def load_adaptyv():
    rows, skipped = [], []
    sources = [Path("runs/archive/studies/adaptyv-stage1-20261018"),
               Path("runs/archive/studies/adaptyv-stage1-heldout3-20261027")]
    for source in sources:
        for path in sorted((ROOT / source / "no_binder_msa").glob("*/result.json")):
            data = read_json(path)
            relative = path.relative_to(ROOT).as_posix()
            if data.get("label") not in ("true", "false"):
                skipped.append({"id": data.get("id"), "label": data.get("label"), "reason": "not_a_binary_wet_label"})
                continue
            metrics = data.get("metrics") or {}
            if any(name not in metrics for name in METRIC_NAMES):
                skipped.append({"id": data.get("id"), "label": data.get("label"), "reason": "missing_fast_metric"})
                continue
            rows.append({"dataset": "adaptyv", "id": data["id"], "target": data["adaptyv_target"],
                         "label": data["label"], "label_kind": "Adaptyv_binary_binding_call",
                         "kd": data.get("kd"), "metrics": {name: metrics[name] for name in METRIC_NAMES},
                         "protocol_sha256": data.get("protocol_sha256"),
                         "source_result": source_record(path, relative)})
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Adaptyv candidate IDs are not unique")
    return rows, skipped


def load_affinity():
    relative = "calibration/affinity-panel/affinity-metrics.csv"
    path = ROOT / relative
    rows = []
    with path.open(newline="") as stream:
        for data in csv.DictReader(stream):
            entry_relative = f"calibration/affinity-panel/{data['pdb']}/panel-entry.json"
            entry = read_json(ROOT / entry_relative)
            rows.append({"dataset": "affinity_panel", "id": data["pdb"], "target": data["ag"],
                         "label": "structural_positive", "kd": float(data["kd"]),
                         "label_kind": "experimentally_observed_complex_with_reported_kd_not_recreated_construct_assay",
                         "affinity_method": entry.get("affinity_method"),
                         "metrics": {name: float(data[name]) for name in METRIC_NAMES},
                         "source_result": source_record(path, relative),
                         "panel_entry": source_record(ROOT / entry_relative, entry_relative)})
    return rows


def retains(row, name, op, threshold):
    value = row["metrics"][name]
    return value >= threshold if op == "ge" else value < threshold


def evaluation(rows, name, op, threshold):
    def group(dataset, label):
        selected = [row for row in rows if row["dataset"] == dataset and row["label"] == label]
        retained = sum(retains(row, name, op, threshold) for row in selected)
        return {"total": len(selected), "retained": retained,
                "retention": retained / len(selected) if selected else None,
                "retention_wilson95": wilson(retained, len(selected))}
    affinity = group("affinity_panel", "structural_positive")
    positive = group("adaptyv", "true")
    negative = group("adaptyv", "false")
    return {"name": name, "op": op, "threshold": threshold,
            "affinity_panel": affinity, "adaptyv_positive": positive, "adaptyv_negative_retained": negative,
            "exploratory_reference_check": {
                "affinity_retention_at_least_0.9": affinity["retention"] >= 0.9,
                "wet_positive_retention_at_least_0.9": positive["retention"] >= 0.9,
                "wet_negative_retention_at_most_0.1": negative["retention"] <= 0.1}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    wet, skipped = load_adaptyv()
    affinity = load_affinity()
    rows = affinity + wet
    scans = [evaluation(rows, name, "lt" if name == "external_pae" else "ge", threshold)
             for name, thresholds in GRID.items() for threshold in thresholds]
    pair_rows = []
    for dataset, label in (("affinity_panel", "structural_positive"), ("adaptyv", "true"), ("adaptyv", "false")):
        group = [row for row in rows if row["dataset"] == dataset and row["label"] == label]
        retained = sum(row["metrics"]["ipsae"] >= 0.7 and row["metrics"]["pdockq2"] >= 0.49 for row in group)
        pair_rows.append({"dataset": dataset, "label": label, "total": len(group), "retained": retained,
                          "retention": retained / len(group), "retention_wilson95": wilson(retained, len(group))})
    targets = {}
    for target in sorted({row["target"] for row in wet}):
        group = [row for row in wet if row["target"] == target]
        targets[target] = {"positive": sum(row["label"] == "true" for row in group),
                           "negative": sum(row["label"] == "false" for row in group)}
    result = {"analysis_version": "v5-fast-screen-wet-replay-20261104",
              "status": "exploratory_uncalibrated_no_production_rejection",
              "created_at": now(), "metric_names": list(METRIC_NAMES),
              "counts": {"affinity_structural_positives": len(affinity),
                         "adaptyv_positive": sum(row["label"] == "true" for row in wet),
                         "adaptyv_negative": sum(row["label"] == "false" for row in wet),
                         "adaptyv_skipped": len(skipped), "adaptyv_targets": len(targets)},
              "adaptyv_targets": targets, "expert_single_seed_threshold_replay": pair_rows,
              "single_metric_scans": scans, "skipped": skipped,
              "row_result_sha256": None,
              "limitations": ["No post-hoc threshold is a frozen production rule.",
                              "Near variants and target groups are not independent observations.",
                              "The affinity panel contains observed complexes, not recreated-construct binding assays.",
                              "The current five-model panel has no V5 pass and cannot calibrate fast-screen-to-V5 recall.",
                              "These scans cannot establish held-out sensitivity or specificity."]}
    row_path = output / "rows.json"
    write_json(row_path, rows)
    result["row_result_sha256"] = file_hash(row_path)
    write_json(output / "summary.json", result)
    print(json.dumps(result["counts"] | {"expert_single_seed_threshold_replay": pair_rows}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
