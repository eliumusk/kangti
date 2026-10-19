"""Run the full reward on pristine seed complexes, repeatedly.

This is the Stage I counterpart to ``seed_geometry_control.py``. It copies a
target's seed complex into a small workspace, submits its exact binder chain
as a candidate, and runs the real reward (fresh AF3 + PyRosetta). It is not a
binding assay; it measures whether the screening protocol accepts a known
experimental complex and whether the verdict is repeatable.
"""
import argparse
import csv
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from biology.structures import pdb_sequences
from settings import load_context
from utils import digest, file_hash, now, read_json, write_json


DEFAULT_TARGETS = ("arc-nl", "cfl1", "lyz", "isg15", "bcma", "vwf-a1", "tigit", "cd47")


def prepare(entry, output, gpu, force, msa_mode=None):
    label, target = entry["id"], entry["target"]
    workspace = output / label
    workspace.mkdir(parents=True, exist_ok=True)
    context = load_context(target, workspace)
    seed = Path(entry["structure"]) if entry.get("structure") else Path(context["target"]["structure_path"])
    if not seed.is_absolute():
        seed = ROOT / seed
    copied = workspace / "seed.pdb"
    if force or not copied.exists():
        shutil.copyfile(seed, copied)
    sequence = pdb_sequences(copied)["B"]
    candidates = [{"id": f"seed-{target}", "sequence": sequence, "structure_file": "seed.pdb"}]
    write_json(workspace / "candidates.json", candidates)
    context["gpu_ids"] = [gpu]
    context["workspace"] = str(workspace)
    context["deadline_unix"] = None
    if msa_mode:
        context["reward"]["measurement_protocol"]["msa_mode"] = msa_mode
        if msa_mode == "none":
            context["reward"]["measurement_protocol"]["target_msa"] = None
    write_json(workspace / "context.json", context)
    return workspace, context


def run_repeat(workspace, repeat, force):
    name = f"reward-{repeat:02d}"
    report_path = workspace / name / "reward-report.json"
    if report_path.exists() and not force:
        report = read_json(report_path)
        candidate = (report.get("candidates") or [{}])[0]
        return {
            "repeat": repeat,
            "status": "reused",
            "candidate_status": candidate.get("status"),
            "failed_rules": candidate.get("failed_rules", []),
            "checks": candidate.get("checks", {}),
            "reward_sha256": report.get("reward_sha256"),
            "protocol_sha256": (report.get("provenance") or {}).get("protocol_sha256"),
            "report": str(report_path),
        }
    if (workspace / name).exists() and force:
        shutil.rmtree(workspace / name)
    command = [
        sys.executable, str(ROOT / "src/tools.py"),
        "--context", str(workspace / "context.json"),
        "--workspace", str(workspace),
        "reward",
        "--candidates", "candidates.json",
        "--output", name,
    ]
    process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=2400)
    record = {"repeat": repeat, "returncode": process.returncode,
              "stdout_tail": process.stdout[-2000:], "stderr_tail": process.stderr[-2000:]}
    if report_path.exists():
        report = read_json(report_path)
        candidate = (report.get("candidates") or [{}])[0]
        record.update({
            "status": "completed",
            "candidate_status": candidate.get("status"),
            "failed_rules": candidate.get("failed_rules", []),
            "checks": candidate.get("checks", {}),
            "reward_sha256": report.get("reward_sha256"),
            "protocol_sha256": (report.get("provenance") or {}).get("protocol_sha256"),
            "report": str(report_path),
        })
    else:
        record["status"] = "failed"
    return record


def run_target(entry, output, gpu, repeats, force, msa_mode=None):
    target = entry["target"]
    workspace, context = prepare(entry, output, gpu, force, msa_mode)
    records = [run_repeat(workspace, repeat, force) for repeat in range(1, repeats + 1)]
    return {
        "id": entry["id"],
        "target": target,
        "site": context["target"]["id"],
        "gpu": gpu,
        "seed_sha256": file_hash(workspace / "seed.pdb"),
        "target_sha256": file_hash(ROOT / "targets" / target / "target.json"),
        "reward_sha256": digest(context["reward"]),
        "protocol_sha256": digest(context["reward"]["measurement_protocol"]),
        "records": records,
    }


def summarize(output, results):
    write_json(output / "summary.json", {"generated_at": now(), "results": results})
    columns = ["id", "target", "site", "repeat", "status", "candidate_status", "failed_rules",
               "sc_rmsd", "pdockq2", "external_plddt", "external_iptm", "external_ptm",
               "external_pae", "ipsae", "interface_hydrophobicity"]
    with (output / "summary.tsv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t")
        writer.writeheader()
        for result in results:
            for record in result["records"]:
                checks = record.get("checks", {})
                row = {
                    "id": result["id"],
                    "target": result["target"],
                    "site": result["site"],
                    "repeat": record["repeat"],
                    "status": record.get("status"),
                    "candidate_status": record.get("candidate_status"),
                    "failed_rules": ",".join(record.get("failed_rules", [])),
                }
                for name in columns[6:]:
                    value = (checks.get(name) or {}).get("value")
                    row[name] = "" if value is None else value
                writer.writerow(row)

    lines = [
        "# Stage I seed control",
        "",
        "Full reward on the pristine `seed-complex.pdb` binder chain. AF3 was run;",
        "this is a protocol ceiling/repeatability check, not a binding assay.",
        "",
        "| id | target | repeat | verdict | failed rules | ipSAE | ipTM | pTM | pAE | interface_hydrophobicity |",
        "|---|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for result in results:
        for record in result["records"]:
            checks = record.get("checks", {})
            def value(name):
                raw = (checks.get(name) or {}).get("value")
                return "" if raw is None else (f"{raw:.3f}" if isinstance(raw, float) else str(raw))
            lines.append(
                f"| `{result['id']}` | `{result['target']}` | {record['repeat']} | {record.get('candidate_status')} | "
                f"{', '.join(record.get('failed_rules', [])) or '—'} | "
                f"{value('ipsae')} | {value('external_iptm')} | {value('external_ptm')} | "
                f"{value('external_pae')} | {value('interface_hydrophobicity')} |")
    lines.extend([
        "",
        "Repeat verdicts should agree; a disagreement is a repeatability finding, not a",
        "candidate-quality finding. A real seed that fails a rule is evidence that the",
        "rule is not a universal binding criterion for that target.",
    ])
    (output / "summary.md").write_text("\n".join(lines) + "\n")


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--targets", nargs="+", default=None)
    p.add_argument("--manifest", type=Path, help="JSON list of {id, target, structure} entries")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--gpus", default="0,1,2,3")
    p.add_argument("--force", action="store_true")
    p.add_argument("--msa-mode", choices=("target", "none"), help="Override the target protocol MSA mode")
    return p


def main():
    args = parser().parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    gpus = [int(gpu) for gpu in args.gpus.split(",") if gpu.strip()]
    if args.manifest:
        manifest = read_json(ROOT / args.manifest if not args.manifest.is_absolute() else args.manifest)
        entries = manifest["entries"] if isinstance(manifest, dict) else manifest
        entries = [entry for entry in entries if not args.targets or entry["target"] in args.targets or entry["id"] in args.targets]
    else:
        targets = args.targets if args.targets is not None else list(DEFAULT_TARGETS)
        entries = [{"id": target, "target": target} for target in targets]
    results = []
    with ThreadPoolExecutor(max_workers=len(gpus)) as pool:
        futures = {
            pool.submit(run_target, entry, output, gpus[index % len(gpus)], args.repeats, args.force, args.msa_mode): entry
            for index, entry in enumerate(entries)
        }
        for future in as_completed(futures):
            entry = futures[future]
            target = entry["target"]
            try:
                result = future.result()
            except Exception as exc:
                write_json(output / entry["id"] / "error.json", {"id": entry["id"], "target": target, "error": str(exc), "at": now()})
                print(f"{entry['id']}: ERROR {exc}")
                continue
            results.append(result)
            statuses = [record.get("candidate_status") for record in result["records"]]
            print(f"{entry['id']}: {statuses}")
    results.sort(key=lambda item: item["id"])
    summarize(output, results)
    print(f"Wrote {output / 'summary.md'}")
    return 0 if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
