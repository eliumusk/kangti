"""Run Stage I (AF3 + ipSAE) on Adaptyv/BoltzGen wet-lab labelled designs.

Unlike ``stage1_control.py`` this consumes a candidate-level manifest: the exact
target and binder sequences are taken from the BoltzGen design CIF, and the
binder may get its own UniRef MSA.  It is calibration-only and never changes
the frozen V2 reward or the target panel.

Labels are never used to choose the AF3 input; they are joined afterwards.
"""
import argparse
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tasks/tools"))

import step  # noqa: E402
from biology import rules  # noqa: E402
from biology.af3 import confidence_metrics  # noqa: E402
from biology.ipsae import calculate as ipsae_calculate  # noqa: E402
from biology.predict import af3_environment, selected_artifacts  # noqa: E402
from settings import load_context  # noqa: E402
from utils import digest, file_hash, inside, read_json, verified_file, write_json  # noqa: E402
from stage1_protocol_ab import input_payload, read_a3m  # noqa: E402

STAGE_I = ("pdockq2", "external_plddt", "external_iptm", "external_ptm", "external_pae", "ipsae")


def safe_id(value):
    return "".join(character if character.isalnum() or character in "-_." else "_" for character in value)


def binder_msa_file(entry):
    for root in ("binder", "binder-heldout"):
        path = ROOT / "calibration/data/adaptyv-msa-20261018" / root / f"{safe_id(entry['id'])}.a3m"
        if path.exists():
            return path
    return ROOT / "calibration/data/adaptyv-msa-20261018/binder" / f"{safe_id(entry['id'])}.a3m"


def run_entry(entry, output, arm, gpu, force):
    directory = output / arm / safe_id(entry["id"])
    result_path = directory / "result.json"
    if result_path.exists() and not force:
        return read_json(result_path)
    directory.mkdir(parents=True, exist_ok=True)
    panel_target = entry.get("panel_target")
    # Held-out Adaptyv targets are not in ``targets/``.  Their AF3 protocol is
    # identical across the calibration panel, so reuse a prepared target only for
    # calculator/toolbox settings; sequences and MSAs always come from the entry.
    context = load_context(panel_target or "pdl1", directory)
    protocol = context["reward"]["measurement_protocol"]
    cfg = context["calculator"]
    target_sequence = entry["target_sequence"]
    binder_sequence = entry["binder_sequence"]

    target_key = panel_target or entry["adaptyv_target"]
    target_msa_path = ROOT / "calibration/data/adaptyv-msa-20261018/target" / f"target-{target_key}.a3m"
    target_msa = read_a3m(target_msa_path, target_sequence, f"{entry['id']} target")
    binder_msa = ""
    if arm == "binder_msa":
        binder_msa_path = binder_msa_file(entry)
        binder_msa = read_a3m(binder_msa_path, binder_sequence, f"{entry['id']} binder")

    inputs = directory / "inputs"
    inputs.mkdir(exist_ok=True)
    write_json(inputs / "seed.json", input_payload(
        {"modelSeeds": protocol["af3_seeds"], "target_sequence": target_sequence},
        binder_sequence, binder_msa, target_msa, {}))
    script = verified_file(ROOT, cfg["af3_script"])
    weights = verified_file(ROOT, cfg["af3_weights"])
    interpreter = Path(cfg["af3_python"])
    python = inside(ROOT, interpreter.parent) / interpreter.name
    argv = [str(python), str(script), "--input_dir", str(inputs),
            "--model_dir", str(weights.parent), "--output_dir", str(directory / "af3-output"),
            "--run_data_pipeline=false", "--run_inference=true",
            "--num_recycles", str(protocol["num_recycles"]),
            "--num_diffusion_samples", str(protocol["num_diffusion_samples"]),
            "--buckets", ",".join(str(value) for value in protocol["buckets"]),
            "--flash_attention_implementation", protocol["flash_attention_implementation"],
            "--compress_large_output_files=false", "--jax_compilation_cache_dir", str(inside(ROOT, cfg["jax_cache"]))]
    env = af3_environment(ROOT, cfg)
    af3_record = directory / "af3" / "af3.json"
    if not af3_record.exists() or read_json(af3_record).get("status") != "completed":
        for stale in (directory / "af3", directory / "af3-output"):
            if stale.exists():
                shutil.rmtree(stale)
        step.run(ROOT, directory / "af3", argv,
                 environment=lambda uuid: env | {"CUDA_VISIBLE_DEVICES": uuid or ""},
                 timeout=cfg["prediction_timeout_seconds"], gpus=[gpu], minimum_free_mb=12000,
                 lease_timeout=3600, record_name="af3.json")
    base = (directory / "af3-output" / "seed").resolve()
    paths, ranking = selected_artifacts(base, protocol, "seed")
    values, missing = confidence_metrics(read_json(paths["full_data"]), read_json(paths["summary"]))
    if missing:
        raise ValueError(f"AF3 output lacks {sorted(missing)}")
    for stale in (directory / "ipsae",):
        if stale.exists():
            shutil.rmtree(stale)
    ipsae, ipsae_details = ipsae_calculate(ROOT, cfg["ipsae"], paths, (directory / "ipsae").resolve(), "A", "B")
    values.update(ipsae)

    checks = {rule["name"]: rule for rule in context["reward"]["rules"]}
    precision = protocol["metric_rounding_decimals"]
    failed = [name for name in STAGE_I if not rules.passes(checks[name], values.get(name), precision)]
    result = {
        "id": entry["id"],
        "adaptyv_target": entry["adaptyv_target"],
        "panel_target": panel_target,
        "label": entry["label"],
        "kd": entry.get("kd"),
        "arm": arm,
        "status": "pass" if not failed else "fail",
        "failed_rules": failed,
        "metrics": values,
        "target_sequence_sha256": digest(target_sequence),
        "binder_sequence_sha256": digest(binder_sequence),
        "target_msa_sha256": file_hash(target_msa_path),
        "binder_msa_sha256": file_hash(binder_msa_file(entry)) if binder_msa else None,
        "protocol_sha256": digest(protocol),
        "selected_rank": ranking,
        "ipsae_table": ipsae_details["table"],
    }
    write_json(result_path, result)
    return result


def summarize(output, results):
    write_json(output / "summary.json", {"results": results})
    lines = [
        "# Adaptyv Stage I calibration",
        "",
        "AF3 + ipSAE only; no PyRosetta geometry. Labels are Adaptyv BLI/SPR calls.",
        "",
        "| id | target | label | arm | verdict | failed rules | ipSAE | ipTM | pTM | pAE | pLDDT | pDockQ2 |",
        "|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for result in sorted(results, key=lambda item: (item["adaptyv_target"], item["id"])):
        metrics = result["metrics"]
        lines.append(
            f"| `{result['id']}` | `{result['adaptyv_target']}` | {result['label']} | {result['arm']} | "
            f"{result['status']} | {', '.join(result['failed_rules']) or '—'} | "
            f"{metrics['ipsae']:.3f} | {metrics['external_iptm']:.3f} | {metrics['external_ptm']:.3f} | "
            f"{metrics['external_pae']:.2f} | {metrics['external_plddt']:.3f} | {metrics['pdockq2']:.3f} |")
    (output / "summary.md").write_text("\n".join(lines) + "\n")


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path,
                   default=Path("calibration/data/adaptyv-nano-20261018/manifest.json"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--arm", choices=("binder_msa", "no_binder_msa"), default="binder_msa")
    p.add_argument("--targets", nargs="+", help="Panel target names")
    p.add_argument("--adaptyv-targets", nargs="+", help="Adaptyv target names (works for unprepared targets)")
    p.add_argument("--labels", nargs="+", choices=("true", "false"), help="Restrict labels")
    p.add_argument("--limit", type=int, help="Maximum entries after filtering")
    p.add_argument("--ids", nargs="+", help="Restrict to these design IDs")
    p.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    p.add_argument("--force", action="store_true")
    return p


def main():
    args = parser().parse_args()
    manifest_path = args.manifest if args.manifest.is_absolute() else ROOT / args.manifest
    manifest = read_json(manifest_path)
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    entries = list(manifest["entries"])
    if args.targets:
        entries = [entry for entry in entries if entry.get("panel_target") in args.targets]
    if args.adaptyv_targets:
        entries = [entry for entry in entries if entry["adaptyv_target"] in args.adaptyv_targets]
    if args.labels:
        entries = [entry for entry in entries if entry["label"] in args.labels]
    if args.ids:
        entries = [entry for entry in entries if entry["id"] in args.ids]
    if args.limit:
        entries = entries[: args.limit]
    if args.arm == "binder_msa":
        ready = []
        skipped = []
        for entry in entries:
            path = binder_msa_file(entry)
            (ready if path.exists() else skipped).append(entry)
        if skipped:
            print(f"Skipping {len(skipped)} designs without binder MSA", flush=True)
        entries = ready
    gpus = [int(value) for value in args.gpus.split(",") if value.strip()]
    results = []
    with ThreadPoolExecutor(max_workers=len(gpus)) as pool:
        futures = {
            pool.submit(run_entry, entry, output, args.arm, gpus[index % len(gpus)], args.force): entry
            for index, entry in enumerate(entries)
        }
        for future in as_completed(futures):
            entry = futures[future]
            try:
                result = future.result()
            except Exception as exc:
                write_json(output / args.arm / safe_id(entry["id"]) / "error.json",
                           {"id": entry["id"], "error": str(exc)})
                print(f"{entry['id']}: ERROR {exc}", flush=True)
                continue
            results.append(result)
            print(f"{entry['id']}: {result['status']} ipSAE={result['metrics']['ipsae']:.3f} "
                  f"ipTM={result['metrics']['external_iptm']:.3f}", flush=True)
    summarize(output, results)
    print(f"Wrote {output / 'summary.md'}")
    return 0 if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
