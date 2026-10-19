"""Train a 3-mer VHH binding prior on AVIDa-hIL6 and score Adaptyv designs.

Calibration-only: no reward.json / targets changes.  This is the sequence-prior
arm used in ``tasks/reports/calibration-signals-20261018.md``.  The model is a
multinomial log-odds score; it is deliberately simple so the result is not
confounded by a large model's capacity.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AA = set("ACDEFGHIKLMNPQRSTVWY")


def kmers(sequence, k=3):
    sequence = sequence.strip().upper()
    return [sequence[i:i + k] for i in range(len(sequence) - k + 1) if set(sequence[i:i + k]) <= AA]


def load_avida(path):
    rows, seen = [], set()
    with path.open() as stream:
        for row in csv.DictReader(stream):
            sequence = (row.get("heavy") or "").strip().upper()
            label = row.get("fitness")
            if not sequence or label not in ("0", "1") or sequence in seen:
                continue
            seen.add(sequence)
            rows.append((sequence, label == "1"))
    return rows


def train(rows):
    counts = [Counter(kmers(sequence)) for sequence, _ in rows]
    vocabulary = set().union(*counts)
    positive, negative = Counter(), Counter()
    positive_total = negative_total = 0
    for counter, label in zip(counts, (label for _, label in rows)):
        if label:
            positive.update(counter)
            positive_total += sum(counter.values())
        else:
            negative.update(counter)
            negative_total += sum(counter.values())
    alpha = 1.0
    return {key: math.log((positive[key] + alpha) / (positive_total + alpha * len(vocabulary)))
                   - math.log((negative[key] + alpha) / (negative_total + alpha * len(vocabulary)))
            for key in vocabulary}


def score(weights, sequence):
    return sum(weights.get(key, 0.0) * count for key, count in Counter(kmers(sequence)).items())


def auc(values, labels):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    index = 0
    while index < len(order):
        end = index
        while end + 1 < len(order) and values[order[end + 1]] == values[order[index]]:
            end += 1
        rank = (index + 1 + end + 1) / 2
        for position in order[index:end + 1]:
            ranks[position] = rank
        index = end + 1
    positives = sum(labels)
    negatives = len(labels) - positives
    if not positives or not negatives:
        return None
    return (sum(rank for rank, label in zip(ranks, labels) if label) - positives * (positives + 1) / 2) / (positives * negatives)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--avida", type=Path, default=Path("calibration/data/avida-hil6/tsuruta2024avida-hIL6_binary.csv"))
    parser.add_argument("--manifest", type=Path, default=Path("calibration/data/adaptyv-nano-20261018/manifest.json"))
    parser.add_argument("--output", type=Path, default=Path("tasks/outputs/sequence-prior-20261018"))
    args = parser.parse_args()
    avida = args.avida if args.avida.is_absolute() else ROOT / args.avida
    manifest = args.manifest if args.manifest.is_absolute() else ROOT / args.manifest
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    rows = load_avida(avida)
    train_rows = [row for row in rows if int(hashlib.sha256(row[0].encode()).hexdigest()[:8], 16) % 10 < 8]
    weights = train(train_rows)
    designs = []
    for entry in json.loads(manifest.read_text())["entries"]:
        if entry["label"] not in ("true", "false"):
            continue
        designs.append({"id": entry["id"], "target": entry["adaptyv_target"], "label": entry["label"] == "true",
                        "score": score(weights, entry["binder_sequence"])})
    by_target = defaultdict(list)
    for design in designs:
        by_target[design["target"]].append(design)
    values = [d["score"] for d in designs]
    labels = [d["label"] for d in designs]
    result = {"avida_unique": len(rows), "avida_train": len(train_rows), "adaptyv": len(designs),
              "adaptyv_positive": sum(labels), "pooled_auc": auc(values, labels),
              "targets": {target: {"n": len(sub), "positives": sum(d["label"] for d in sub),
                                   "auc": auc([d["score"] for d in sub], [d["label"] for d in sub])}
                          for target, sub in sorted(by_target.items())}}
    (output / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    lines = ["# VHH 3-mer sequence prior on Adaptyv", "",
             f"- AVIDa-hIL6 unique: {len(rows)}; train split: {len(train_rows)}",
             f"- Adaptyv labelled: {len(designs)} ({sum(labels)} positive)",
             f"- pooled AUC: {result['pooled_auc']:.3f}", "",
             "| target | n | pos | AUC |", "|---|---:|---:|---:|"]
    for target, item in result["targets"].items():
        value = "—" if item["auc"] is None else f"{item['auc']:.3f}"
        lines.append(f"| `{target}` | {item['n']} | {item['positives']} | {value} |")
    (output / "analysis.md").write_text("\n".join(lines) + "\n")
    print(f"Wrote {output / 'analysis.md'}")


if __name__ == "__main__":
    main()
