"""Build a candidate-level calibration manifest from the Adaptyv/BoltzGen data.

The Adaptyv summaries contain wet-lab BLI/SPR labels for BoltzGen designs.  The
generated CIFs contain the exact target/binder sequences used for design.  This
tool joins both, verifies every binder sequence occurs exactly once in its CIF,
and records construct-level differences against the prepared target panel.

Calibration-only: it never edits ``targets/`` or the frozen V2 reward.
"""
import argparse
import collections
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "tasks/boltzgen-paper-targets/adaptyv_data"

# Adaptyv target name -> (generated_structures directory, prepared panel target)
TARGET_MAP = {
    "AMBP": ("3qkg", None),
    "GM2A": ("1g13", None),
    "HNMT": ("1jqd", "hnmt"),
    "IDI2": ("2pny", "idi2"),
    "IL-7RA": ("il7ra", None),
    "Insulin": ("insulin", None),
    "MZB1": ("7aah", "mzb1"),
    "ORM2": ("3apu", None),
    "PDGFR": ("pdgfr", None),
    "PDL1": ("pdl1", "pdl1"),
    "PHYH": ("2a1x", "phhy"),
    "PMVK": ("3ch4", "pmvk"),
    "RFK": ("1nb0", "rfk"),
    "TNFa": ("tnfalpha", "tnf"),
}


def read_entity_sequences(path):
    """Return [(entity_id, sequence)] from a minimal mmCIF _entity_poly loop."""
    lines = Path(path).read_text().splitlines()
    entities = []
    index = 0
    while index < len(lines):
        if lines[index].strip() != "loop_":
            index += 1
            continue
        cursor = index + 1
        columns = []
        while cursor < len(lines) and lines[cursor].strip().startswith("_"):
            columns.append(lines[cursor].strip())
            cursor += 1
        rows = []
        while cursor < len(lines):
            line = lines[cursor].strip()
            if not line or line.startswith("#") or line.startswith("_") or line == "loop_":
                break
            rows.append(line)
            cursor += 1
        index = cursor
        if "_entity_poly.pdbx_seq_one_letter_code" not in columns:
            continue
        for row in rows:
            values = re.findall(r"'[^']*'|\"[^\"]*\"|\S+", row)
            record = dict(zip(columns, values))
            entity_id = record["_entity_poly.entity_id"].strip("'\"")
            sequence = record["_entity_poly.pdbx_seq_one_letter_code"].strip("'\"")
            entities.append((entity_id, sequence))
    return entities


def quality_rank(path):
    match = re.match(r"qualityrank(\d+)_", Path(path).name)
    if not match:
        raise ValueError(f"Cannot parse quality rank from {path}")
    return int(match.group(1))


def target_csv_records():
    """Yield (adaptyv_target, design_name, replicate_rows, cif_path)."""
    for path in sorted((DATA / "summaries").glob("*.csv")):
        match = re.match(r"^(.+?)_(?:[Bb]inders_)?summary\.csv$", path.name)
        if not match:
            raise ValueError(f"Unrecognized summary filename: {path.name}")
        target = match.group(1)
        rows = list(csv.DictReader(path.open(encoding="utf-8-sig")))
        by_design = collections.defaultdict(list)
        for row in rows:
            if "nano" not in row["name"]:
                continue
            by_design[row["name"]].append(row)
        directory = TARGET_MAP[target][0]
        cifs = list((DATA / "generated_structures" / directory).glob("*.cif"))
        for design, replicates in by_design.items():
            matches = [path for path in cifs if design in path.name]
            if len(matches) != 1:
                raise ValueError(f"{target}/{design}: expected one CIF, found {len(matches)}")
            yield target, design, replicates, matches[0]


def construct_match(prepared, generated):
    if prepared is None:
        return "not_prepared"
    if prepared == generated:
        return "exact"
    if prepared.startswith(generated) or generated.startswith(prepared):
        return "terminal_extension"
    if prepared in generated or generated in prepared:
        return "internal_insertion"
    return "different_construct"


def build():
    entries = []
    target_sequences = {}
    for target, design, replicates, cif in target_csv_records():
        sequences = [sequence for _, sequence in read_entity_sequences(cif)]
        if len(sequences) != 2:
            raise ValueError(f"{cif}: expected two polymer entities, found {len(sequences)}")
        binder_sequence = replicates[0]["sequence"]
        hits = [sequence for sequence in sequences if sequence == binder_sequence]
        if len(hits) != 1:
            raise ValueError(f"{design}: binder sequence not found exactly once in {cif}")
        target_sequence = next(sequence for sequence in sequences if sequence != binder_sequence)
        target_sequences.setdefault(target, target_sequence)

        labels = sorted({row["binding"] for row in replicates})
        if len(labels) != 1:
            raise ValueError(f"{design}: conflicting replicate labels {labels}")
        label = labels[0]
        kd = None
        for row in replicates:
            if row.get("kd") not in (None, "", "null"):
                kd = float(row["kd"])
                break
        entry = {
            "id": design,
            "adaptyv_target": target,
            "panel_target": TARGET_MAP[target][1],
            "label": label,
            "label_definition": {
                "true": "binding=true in Adaptyv summary",
                "false": "binding=false in Adaptyv summary",
                "unknown": "binding=unknown or expression=none",
            }[label],
            "replicates": [
                {
                    "replicate": int(row["replicate"]),
                    "binding": row["binding"],
                    "kd": None if row.get("kd") in (None, "", "null") else float(row["kd"]),
                    "expression": row["expression"],
                    "binding_strength": row["binding_strength"],
                    "confidence": row["confidence"],
                    "method": row["method"],
                }
                for row in sorted(replicates, key=lambda item: int(item["replicate"]))
            ],
            "kd": kd,
            "sequence": binder_sequence,
            "binder_sequence": binder_sequence,
            "target_sequence": target_sequence,
            "structure": str(cif.relative_to(ROOT)),
            "quality_rank": quality_rank(cif),
            "prepared_target_exists": TARGET_MAP[target][1] is not None,
        }
        entries.append(entry)

    prepared = {}
    for target, sequence in target_sequences.items():
        panel = TARGET_MAP[target][1]
        if panel is None:
            continue
        spec = json.loads((ROOT / "targets" / panel / "target.json").read_text())["targets"][0]
        prepared_sequence = spec["chain_sequences"]["A"]
        prepared[target] = {
            "panel_target": panel,
            "prepared_length": len(prepared_sequence),
            "generated_length": len(sequence),
            "construct_match": construct_match(prepared_sequence, sequence),
        }

    by_target = collections.defaultdict(lambda: {"true": 0, "false": 0, "unknown": 0})
    for entry in entries:
        by_target[entry["adaptyv_target"]][entry["label"]] += 1
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": str(DATA.relative_to(ROOT)),
        "label_source": "Adaptyv BLI/SPR binding calls",
        "candidate_kind": "nano",
        "entries": entries,
        "targets": {
            target: {
                "prepared": bool(TARGET_MAP[target][1]),
                **(prepared.get(target) or {}),
                "designs": counts["true"] + counts["false"] + counts["unknown"],
                **counts,
                "eligibility": (
                    "unprepared" if not TARGET_MAP[target][1]
                    else "eligible" if counts["true"] >= 3 and counts["false"] >= 3
                    else "provisional" if counts["true"] > 0
                    else "uncalibrated"
                ),
            }
            for target, counts in sorted(by_target.items())
        },
    }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path("calibration/data/adaptyv-nano-20261018/manifest.json"))
    args = parser.parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest = build()
    output.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {output}")
    for target, info in manifest["targets"].items():
        print(f"{target:8s} {info['eligibility']:12s} designs={info['designs']:2d} "
              f"pos={info['true']:2d} neg={info['false']:2d} unk={info['unknown']} "
              f"match={info.get('construct_match', '-')}")
    counts = collections.Counter(entry["label"] for entry in manifest["entries"])
    print(f"total designs={len(manifest['entries'])} labels={dict(counts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
