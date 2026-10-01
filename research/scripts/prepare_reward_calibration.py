"""Import measured PD-L1 references; missing/failing assays are never invented negatives.

This is calibration data preparation, outside the agent tool/experience mounts.
Run with the bundled Python (openpyxl), an explicit source lock and a fresh output.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def observation(raw, assay, source_cell, unit="nM"):
    result = {"assay": assay, "raw_value": raw, "source_cell": source_cell,
              "value": None, "unit": unit, "binding_label": None}
    if raw is None or str(raw).strip() == "":
        result["status"] = "unreported_not_negative"
    elif type(raw) in (int, float) and math.isfinite(raw) and raw > 0:
        result.update(value=raw, status="reported_numeric", binding_label="reported_binding")
    elif raw == "non-binder":
        result.update(status="reported_nonbinder", binding_label="reported_nonbinding")
    elif raw == "Fail":
        result["status"] = "assay_failure_meaning_unresolved"
    else:
        raise ValueError(f"Unreviewed observation at {source_cell}: {raw!r}")
    return result


def sequence(value):
    if not isinstance(value, str) or not value or set(value) - set("ACDEFGHIKLMNPQRSTVWY"):
        raise ValueError("Expected an explicitly specified canonical protein sequence")
    return value


def germinal_case(name, well, seq, raw, sheet, row):
    nanobody = sheet == "PDL1 nanobody"
    chains = seq.split(":")
    if len(chains) != (1 if nanobody else 2):
        raise ValueError("Unexpected source antibody chain count")
    cell = f"'{sheet}'!{'R' if nanobody else 'E'}{row}"
    if nanobody or raw is None:
        observations = [observation(raw, "BLI" if nanobody else "unspecified", cell)]
    else:
        observations = []
        for part in raw.split("; "):
            match = re.fullmatch(r"(\d+(?:\.\d+)?|non-binder) \((SPR|BLI)\)", part)
            if not match:
                raise ValueError(f"Unreviewed mixed assay label: {raw}")
            value, assay = match.groups()
            observations.append(observation(value if value == "non-binder" else float(value), assay, cell))
    parent = name.rsplit("_", 2)[0]
    return {"id": f"germinal:{sheet}:{well}", "source_id": "germinal-tested-designs",
            "source_row": row, "name": name, "well": well, "target": "PD-L1",
            "source_format": "VHH" if nanobody else "scFv (source sheet; colon-separated chains include constants)",
            "binder_sequences": [sequence(s) for s in chains], "target_sequence": None,
            "parent_group": f"germinal:{sheet}:{parent}", "split": "development_only",
            "observations": observations,
            "prediction_readiness": "target_construct_and_original_design_structure_unresolved",
            "label_scope": "BLI confirmed hit or unreported; unreported is not a measured negative"}


def flab_cases(spr_rows, ec50_rows):
    spr = {r["Antibody_Name"]: r for r in spr_rows}
    if len(spr) != len(spr_rows) or len({r["Antibody_Name"] for r in ec50_rows}) != len(ec50_rows):
        raise ValueError("Duplicate antibody ID within source assay")
    if set(spr) - {r["Antibody_Name"] for r in ec50_rows}:
        raise ValueError("SPR-only records require explicit mapping")
    cases = []
    for index, r in enumerate(ec50_rows, 2):
        name = r["Antibody_Name"]
        kd_raw, ec_raw = r["SPR kinetics - KD (nM)"], r["Cell Display  - EC50 (nM)"]
        kd = kd_raw if kd_raw == "Fail" else float(kd_raw)
        ec50 = float(ec_raw)
        if float(r["fitness"]) != ec50:
            raise ValueError("EC50 fitness transformation has changed")
        if name in spr:
            other = spr[name]
            for column in ("heavy", "light", "antigen_seq", "SPR kinetics - KD (nM)"):
                if other[column] != r[column]:
                    raise ValueError(f"Cross-assay source disagreement for {name}: {column}")
            if not math.isclose(float(other["fitness"]), 9 - math.log10(kd), abs_tol=1e-10):
                raise ValueError("SPR fitness must be -log10(KD in M); direction not guessed from README")
        elif kd != "Fail":
            raise ValueError("Finite SPR value absent from SPR table")
        cases.append({"id": f"flab:{name}", "source_id": "flab-pdl1-ec50", "source_row": index,
                      "name": name, "target": "PD-L1", "source_format": "paired VH/VL",
                      "binder_sequences": [sequence(r["heavy"]), sequence(r["light"])],
                      "target_sequence": sequence(r["antigen_seq"]),
                      "parent_group": "kothiwal2025:PDL1:VH1-69", "split": "development_only",
                      "observations": [observation(kd, "SPR", f"CSV row {index}: SPR kinetics - KD (nM)"),
                                       observation(ec50, "cell_display_EC50", f"CSV row {index}: Cell Display  - EC50 (nM)")],
                      "prediction_readiness": "paired_chain_adapter_and_source_sequence_mapping_review_required",
                      "label_scope": "Selected antibodies; Fail is not an established nonbinding label"})
    return cases


def prepare(config, source_dir, output):
    import openpyxl
    source_paths = {}
    for item in config["data_sources"]:
        path = source_dir / item["local_path"]
        if sha256(path) != item["sha256"]:
            raise ValueError(f"Source hash changed: {path}")
        source_paths[item["id"]] = path
    workbook = openpyxl.load_workbook(source_paths["germinal-tested-designs"], data_only=True, read_only=True)
    cases = []
    for sheet in ("PDL1 nanobody", "PD-L1 scFv"):
        for rownum, row in enumerate(workbook[sheet].iter_rows(min_row=2, values_only=True), 2):
            if row[0] is None:
                if any(value is not None for value in row):
                    raise ValueError(f"Unnamed source row: {sheet}:{rownum}")
                continue
            cases.append(germinal_case(row[0], row[1], row[3], row[17 if sheet == "PDL1 nanobody" else 4], sheet, rownum))
    def read_csv(key):
        with source_paths[key].open(newline="") as stream:
            return list(csv.DictReader(stream))
    cases += flab_cases(read_csv("flab-pdl1-spr"), read_csv("flab-pdl1-ec50"))
    ids = [case["id"] for case in cases]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate case ID")
    output.mkdir(parents=True, exist_ok=False)
    panel = output / "cases.jsonl"
    panel.write_text("".join(json.dumps(case, ensure_ascii=False, allow_nan=False) + "\n" for case in cases))
    audit = {"schema_version": 1, "cases": len(cases), "panel_sha256": sha256(panel),
             "sources": config["data_sources"], "scientifically_calibrated": False,
             "all_cases_development_only": True, "final_holdout_created": False,
             "label_counts": {}, "formats": {}}
    for case in cases:
        fmt = case["source_format"]
        audit["formats"][fmt] = audit["formats"].get(fmt, 0) + 1
        for obs in case["observations"]:
            key = f'{case["source_id"]}:{obs["assay"]}:{obs["status"]}'
            audit["label_counts"][key] = audit["label_counts"].get(key, 0) + 1
    (output / "audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("research/configs/verification/reward-calibration-v1.json"))
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(json.loads(args.config.read_text()), args.source_dir, args.output), indent=2))
