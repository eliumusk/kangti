"""Run Chai-1 on Adaptyv/BoltzGen designs with the target MSA only.

Calibration-only: never changes ``reward.json`` or ``targets/``.  This is the
Chai-1 arm used in ``tasks/reports/calibration-signals-20261018.md``.
"""
import argparse
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import step  # noqa: E402

CHAI = ROOT / "assets/envs/germinal/bin/chai-lab"
MSA_ROOT = ROOT / "calibration/data/adaptyv-msa-20261018/target"


def safe(value):
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in value)


def target_pqt(target, cache, force=False):
    directory = cache / safe(target)
    found = sorted(directory.glob("*.aligned.pqt")) if directory.exists() else []
    if found and not force:
        return directory
    directory.mkdir(parents=True, exist_ok=True)
    source = MSA_ROOT / f"target-{target}.a3m"
    if not source.exists():
        raise FileNotFoundError(source)
    work = directory / "a3m"
    work.mkdir(exist_ok=True)
    shutil.copyfile(source, work / "msa.a3m")
    subprocess.run([str(CHAI), "a3m-to-pqt", str(work), "--output-directory", str(directory)],
                   check=True, capture_output=True, text=True)
    return directory


def run_entry(entry, output, cache, gpu, samples, seed, force):
    name = safe(entry["id"])
    directory = output / name
    result_path = directory / "result.json"
    if result_path.exists() and not force:
        return json.loads(result_path.read_text())
    directory.mkdir(parents=True, exist_ok=True)
    fasta = directory / "complex.fasta"
    fasta.write_text(f">protein|target\n{entry['target_sequence']}\n>protein|binder\n{entry['binder_sequence']}\n")
    step_dir = directory / "chai"
    if step_dir.exists():
        shutil.rmtree(step_dir)
    out = step_dir / "out"
    argv = [str(CHAI), "fold", str(fasta), str(out), "--msa-directory", str(target_pqt(entry["adaptyv_target"], cache)),
            "--device", "cuda:0", "--num-diffn-samples", str(samples), "--seed", str(seed)]
    environment = {"CHAI_DOWNLOADS_DIR": str(ROOT / "assets/models/germinal/chai/downloads"),
                   "DISABLE_PANDERA_IMPORT_WARNING": "True"}
    record, _ = step.run(ROOT, step_dir, argv,
                         environment=lambda uuid: environment | {"CUDA_VISIBLE_DEVICES": uuid or ""},
                         timeout=1800, gpus=[gpu], minimum_free_mb=12000, lease_timeout=3600,
                         record_name="chai.json")
    scores = np.load(out / "scores.model_idx_0.npz")
    metrics = {key: float(scores[key].ravel()[0]) for key in ("aggregate_score", "ptm", "iptm")}
    metrics["pair_iptm_target_binder"] = float(scores["per_chain_pair_iptm"].ravel()[1])
    metrics["clashes"] = bool(scores["has_inter_chain_clashes"].ravel()[0])
    result = {"id": entry["id"], "adaptyv_target": entry["adaptyv_target"], "panel_target": entry.get("panel_target"),
              "label": entry["label"], "arm": "chai1_target_msa", "status": record["status"], "metrics": metrics}
    result_path.write_text(json.dumps(result, indent=2) + "\n")
    return result


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, default=Path("calibration/data/adaptyv-nano-20261018/manifest.json"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--adaptyv-targets", nargs="+")
    p.add_argument("--labels", nargs="+", choices=("true", "false"))
    p.add_argument("--limit", type=int)
    p.add_argument("--ids", nargs="+")
    p.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    p.add_argument("--samples", type=int, default=1)
    p.add_argument("--seed", type=int, default=20260929)
    p.add_argument("--force", action="store_true")
    return p


def main():
    args = parser().parse_args()
    manifest = json.loads((ROOT / args.manifest).read_text() if not args.manifest.is_absolute() else args.manifest.read_text())
    output = args.output if args.output.is_absolute() else ROOT / args.output
    cache = output / "msa-cache"
    output.mkdir(parents=True, exist_ok=True)
    entries = list(manifest["entries"])
    if args.adaptyv_targets:
        entries = [e for e in entries if e["adaptyv_target"] in args.adaptyv_targets]
    if args.labels:
        entries = [e for e in entries if e["label"] in args.labels]
    if args.ids:
        entries = [e for e in entries if e["id"] in args.ids]
    if args.limit:
        entries = entries[: args.limit]
    gpus = [int(value) for value in args.gpus.split(",") if value.strip()]
    results = []
    with ThreadPoolExecutor(max_workers=len(gpus)) as pool:
        futures = {pool.submit(run_entry, e, output, cache, gpus[i % len(gpus)], args.samples, args.seed, args.force): e
                   for i, e in enumerate(entries)}
        for future in as_completed(futures):
            entry = futures[future]
            try:
                result = future.result()
                results.append(result)
                print(f"{entry['id']}: {result['status']} ipTM={result['metrics']['iptm']:.3f}", flush=True)
            except Exception as exc:
                print(f"{entry['id']}: ERROR {exc}", flush=True)
    (output / "summary.json").write_text(json.dumps({"results": results}, indent=2) + "\n")
    print(f"Wrote {output / 'summary.json'}")
    return 0 if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
