#!/usr/bin/env python3
"""Decoy rejection under both MSA modes: do decoys still fail with binder MSA?

Runs the 65-target decoy library's entries for the 10-target portfolio
(targets with true seeds only — decoys need the experimental target chain)
through direct pinned-AF3 in two arms:
  v2         target MSA only (production protocol)
  binder_msa target MSA + the decoy scaffold's own UniRef MSA

Question: the binder-MSA arm lifted real-binder recall 2/33 -> 16/33 on the
SAbDab panel (Round 3). If decoys also pass, the gain is not free.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tasks/tools"))

from biology.structures import pdb_sequences  # noqa: E402
from utils import read_json, write_json  # noqa: E402

from affinity_panel_reward import fetch_msa  # noqa: E402

DECOYS = ROOT / "calibration" / "data" / "decoy-complexes-20261018"
OUT = ROOT / "calibration" / "decoy-arms"
TARGETS = ["cfl1", "cep164-ntd", "dcx", "gsn", "isg15", "bcma"]
SCAFFOLDS = ["7D12", "VHH2"]
STAGE_I = {"external_iptm": 0.75, "ipsae": 0.6, "pdockq2": 0.23,
           "external_plddt": 0.8, "external_ptm": 0.8, "external_pae": 8.0}
_MSA_LOCK = threading.Lock()


def run_decoy_arm(target, scaffold, arm, gpu, force=False):
    import step
    from biology.af3 import confidence_metrics
    from biology.ipsae import calculate as ipsae_calculate
    from biology.predict import af3_environment, selected_artifacts
    from stage1_protocol_ab import input_payload, read_a3m
    from settings import load_context
    from utils import verified_file, inside

    ws = OUT / target / f"{scaffold}-{arm}"
    result_path = ws / "result.json"
    if result_path.exists() and not force:
        return read_json(result_path)

    decoy_pdb = DECOYS / target / f"{scaffold}-decoy.pdb"
    if not decoy_pdb.exists():
        return None
    context = load_context(target, ws)
    protocol = context["reward"]["measurement_protocol"]
    cfg = context["calculator"]
    target_spec = context["target"]
    target_seq = target_spec["chain_sequences"]["A"]
    binder_seq = pdb_sequences(decoy_pdb)["B"]

    target_msa = read_a3m(ROOT / "targets" / target / "target.a3m", target_seq, f"{target} target")
    binder_msa = ""
    if arm == "binder_msa":
        binder_path = OUT / f"scaffold-msa-{scaffold}.a3m"
        if not binder_path.exists():
            with _MSA_LOCK:
                fetch_msa(binder_seq, binder_path, f"{scaffold}-scaffold")
        binder_msa = read_a3m(binder_path, binder_seq, f"{scaffold} binder")

    ws.mkdir(parents=True, exist_ok=True)
    inputs = ws / "inputs"
    if inputs.exists():
        shutil.rmtree(inputs)
    inputs.mkdir(parents=True)
    payload = input_payload(
        {"modelSeeds": protocol["af3_seeds"], "target_sequence": target_seq},
        binder_seq, binder_msa, target_msa, {})
    payload["name"] = "decoy"
    write_json(inputs / "decoy.json", payload)

    script = verified_file(ROOT, cfg["af3_script"])
    weights = verified_file(ROOT, cfg["af3_weights"])
    interpreter = Path(cfg["af3_python"])
    python = inside(ROOT, interpreter.parent) / interpreter.name
    argv = [str(python), str(script), "--input_dir", str(inputs),
            "--model_dir", str(weights.parent), "--output_dir", str(ws / "af3-output"),
            "--run_data_pipeline=false", "--run_inference=true",
            "--num_recycles", str(protocol["num_recycles"]),
            "--num_diffusion_samples", str(protocol["num_diffusion_samples"]),
            "--buckets", ",".join(str(v) for v in protocol["buckets"]),
            "--flash_attention_implementation", protocol["flash_attention_implementation"],
            "--compress_large_output_files=false",
            "--jax_compilation_cache_dir", str(inside(ROOT, cfg["jax_cache"]))]
    env = af3_environment(ROOT, cfg)
    af3_record = ws / "af3" / "af3.json"
    if not af3_record.exists() or read_json(af3_record).get("status") != "completed":
        for stale in (ws / "af3", ws / "af3-output"):
            if stale.exists():
                shutil.rmtree(stale)
        step.run(ROOT, ws / "af3", argv,
                 environment=lambda uuid: env | {"CUDA_VISIBLE_DEVICES": uuid or ""},
                 timeout=cfg["prediction_timeout_seconds"], gpus=[gpu], minimum_free_mb=12000,
                 lease_timeout=3600, record_name="af3.json")
    base = (ws / "af3-output" / "decoy").resolve()
    paths, ranking = selected_artifacts(base, protocol, "decoy")
    values, missing = confidence_metrics(read_json(paths["full_data"]), read_json(paths["summary"]))
    if missing:
        raise ValueError(f"AF3 output lacks {sorted(missing)}")
    if (ws / "ipsae").exists():
        shutil.rmtree(ws / "ipsae")
    ipsae, _ = ipsae_calculate(ROOT, cfg["ipsae"], paths, (ws / "ipsae").resolve(), "A", "B")
    values.update(ipsae)
    result = {"target": target, "scaffold": scaffold, "arm": arm, "metrics": values}
    write_json(result_path, result)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gpus", default="0,1,2,3,4,5,6,7")
    ap.add_argument("--arms", default="v2,binder_msa")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    gpus = [int(g) for g in args.gpus.split(",")]
    arms = args.arms.split(",")
    from concurrent.futures import ThreadPoolExecutor

    def work(item):
        i, (t, sc, arm) = item
        rep = run_decoy_arm(t, sc, arm, gpus[i % len(gpus)], force=args.force)
        return f"{t}[{sc},{arm}]: {'ok' if rep else 'MISSING'}"

    jobs = [(t, sc, arm) for arm in arms for t in TARGETS for sc in SCAFFOLDS]
    with ThreadPoolExecutor(max_workers=len(gpus)) as ex:
        for line in ex.map(work, list(enumerate(jobs))):
            print(line)

    # summarize
    print("\n=== decoy rejection by arm ===")
    for arm in arms:
        rows = []
        for t in TARGETS:
            for sc in SCAFFOLDS:
                p = OUT / t / f"{sc}-{arm}" / "result.json"
                if p.exists():
                    rows.append(read_json(p))
        stage1_fail = 0
        iptms = []
        for r in rows:
            m = r["metrics"]
            iptms.append(m.get("external_iptm"))
            fails = [k for k, thr in STAGE_I.items()
                     if not (m.get(k, 0) > thr if k != "external_pae" else m.get(k, 99) < thr)]
            if fails:
                stage1_fail += 1
        print(f"  {arm:<12} decoys rejected at Stage-I: {stage1_fail}/{len(rows)}"
              f" | ipTM med={sorted(iptms)[len(iptms)//2] if iptms else '-'}"
              f" max={max(iptms) if iptms else '-'}")


if __name__ == "__main__":
    raise SystemExit(main())
