"""Offline V3 draft: re-score cached metrics with interface_hydrophobicity demoted.

This is a measurement-only draft. It does not change ``reward.json`` and does
not run AF3. It answers one question: if a real, unmodified seed fails the
hydrophobicity preference, how many candidates would change verdict if that
preference stopped being a hard gate?
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from biology import rules
from utils import now, read_json, write_json


STAGE_I = ("pdockq2", "external_plddt", "external_iptm", "external_ptm", "external_pae", "ipsae")
STAGE_G = ("sc_rmsd", "clashes", "binder_near_hotspot", "cdr3_hotspot_contacts",
           "percent_interface_cdr", "interface_shape_comp", "interface_hbonds",
           "surface_hydrophobicity", "interface_hydrophobicity")
DEMOTED = ("interface_hydrophobicity",)


def passes_all(metrics, checks, names, precision):
    for name in names:
        rule = checks[name]
        value = metrics.get(name)
        if value is None:
            return False
        if not rules.passes(rule, value, precision):
            return False
    return True


def verdict(metrics, reward, demoted):
    precision = reward.get("measurement_protocol", {}).get("metric_rounding_decimals", 4)
    checks = {rule["name"]: rule for rule in reward["rules"]}
    if not passes_all(metrics, checks, STAGE_I, precision):
        return False
    geometry = tuple(name for name in STAGE_G if name not in demoted)
    return passes_all(metrics, checks, geometry, precision)


def seed_status(output_root):
    status = {}
    for path in output_root.glob("*/reward-01/reward-report.json"):
        report = read_json(path)
        candidate = (report.get("candidates") or [{}])[0]
        checks = candidate.get("checks", {})
        stage1_failed = [name for name in STAGE_I
                         if (checks.get(name) or {}).get("status") == "fail"]
        status[path.parent.parent.name] = "fail" if stage1_failed else "pass"
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metrics", type=Path, default=Path("tasks/outputs/reward-audit/metrics.json"))
    parser.add_argument("--candidates", type=Path, default=Path("tasks/outputs/reward-audit/candidates.tsv"))
    parser.add_argument("--stage1", type=Path, default=Path("tasks/outputs/stage1-control-20261018"))
    parser.add_argument("--output", type=Path, default=Path("tasks/outputs/reward-v3-rescore-20261018"))
    parser.add_argument("--demote", nargs="+", default=list(DEMOTED))
    args = parser.parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    reward = read_json(ROOT / "src/biology/reward.json")
    metrics = read_json(args.metrics)
    meta = {}
    for row in csv.DictReader((ROOT / args.candidates).open(), delimiter="\t"):
        meta[(row["report"], row["id"])] = row
    seeds = seed_status(ROOT / args.stage1) if (ROOT / args.stage1).exists() else {}

    rows = []
    for key, values in metrics.items():
        report, candidate_id = key.split("\t", 1)
        info = meta.get((report, candidate_id), {})
        v2 = verdict(values, reward, ())
        v3 = verdict(values, reward, tuple(args.demote))
        rows.append({
            "report": report, "id": candidate_id, "site": info.get("site", ""),
            "label": info.get("label", ""), "v2": v2, "v3": v3,
            "newly_admitted": v3 and not v2,
            "seed_stage1": seeds.get(info.get("target", ""), "unknown"),
        })

    total = len(rows)
    v2_count = sum(row["v2"] for row in rows)
    v3_count = sum(row["v3"] for row in rows)
    admitted = [row for row in rows if row["newly_admitted"]]
    by_site = defaultdict(lambda: {"total": 0, "v2": 0, "v3": 0, "new": 0, "seed": "unknown"})
    for row in rows:
        item = by_site[row["site"]]
        item["total"] += 1
        item["v2"] += row["v2"]
        item["v3"] += row["v3"]
        item["new"] += row["newly_admitted"]
        if row["seed_stage1"] != "unknown":
            item["seed"] = row["seed_stage1"]

    summary = {
        "generated_at": now(),
        "change": "demote " + ", ".join(args.demote) + " from hard gate to design preference",
        "total": total, "v2_pass": v2_count, "v3_pass": v3_count,
        "v2_rate": v2_count / total if total else None,
        "v3_rate": v3_count / total if total else None,
        "newly_admitted": len(admitted),
        "newly_admitted_by_seed_status": Counter(row["seed_stage1"] for row in admitted),
        "newly_admitted_by_site": Counter(row["site"] for row in admitted),
        "rows": rows,
    }
    write_json(output / "summary.json", summary)

    lines = [
        "# V3 draft: demote " + ", ".join(args.demote),
        "",
        "Offline re-score of cached metrics. No AF3 was run; `reward.json` was not changed.",
        "",
        f"- candidates: **{total}**",
        f"- V2 pass: **{v2_count}** ({summary['v2_rate']:.2%})",
        f"- V3 draft pass: **{v3_count}** ({summary['v3_rate']:.2%})",
        f"- newly admitted: **{len(admitted)}**",
        "",
        "## Newly admitted by site",
        "",
        "| site | new | seed Stage I |",
        "|---|---:|---|",
    ]
    for site, item in sorted(by_site.items(), key=lambda kv: -kv[1]["new"]):
        if item["new"]:
            lines.append(f"| `{site}` | {item['new']} | {item['seed']} |")
    lines.extend([
        "",
        "## Newly admitted by seed Stage I status",
        "",
        "| seed Stage I | new |",
        "|---|---:|",
    ])
    for status, count in summary["newly_admitted_by_seed_status"].most_common():
        lines.append(f"| {status} | {count} |")
    lines.extend([
        "",
        "A candidate admitted on a target whose pristine seed fails Stage I is not yet",
        "evidence of a real binder; that target is `provisional` until the protocol is fixed.",
    ])
    (output / "summary.md").write_text("\n".join(lines) + "\n")
    (output / "newly-admitted.tsv").write_text(
        "site\tid\tlabel\tseed_stage1\treport\n" + "".join(
            f"{row['site']}\t{row['id']}\t{row['label']}\t{row['seed_stage1']}\t{row['report']}\n"
            for row in admitted))
    print(f"total={total} v2={v2_count} v3={v3_count} newly_admitted={len(admitted)}")
    print(f"Wrote {output / 'summary.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
