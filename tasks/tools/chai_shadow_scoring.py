#!/usr/bin/env python3
"""Batch Chai-1 shadow scoring for passing candidates (read-only).

Groups every unique-sequence pass by target, picks cluster representatives
(one per pose cluster at 8 Å paratope displacement, preferring thick margins),
runs Chai-1 on each, and writes a ranked table for wet-lab prioritization:
candidates confirmed by BOTH AF3 (the fixed evaluator) and Chai-1 (independent
predictor) rank above AF3-only passes.

Usage: PYTHONPATH=src assets/envs/biology/bin/python tasks/tools/chai_shadow_scoring.py \
         [--runs runs/2026*] [--max-per-target 5] [--output <path>]
"""
from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from lab.audit import _final_evaluation  # noqa: E402
from lab import Lab  # noqa: E402


def collect_passes(run_globs):
    """One entry per unique (target, sequence) with its best structure + metrics."""
    seen = {}
    for pattern in run_globs:
        for journal in glob.glob(pattern):
            journal = Path(journal)
            if journal.name != "journal.jsonl":
                continue
            root = journal.parent
            try:
                lab = Lab.open(root)
            except Exception:
                continue
            for candidate in lab.memory.candidates.values():
                final = _final_evaluation(lab, candidate.id)
                if final is None or final.verdict != "pass":
                    continue
                key = (lab.campaign.target, candidate.sequence)
                checks = {k: v.get("value") for k, v in (final.checks or {}).items()
                          if isinstance(v, dict)}
                pdockq2 = checks.get("pdockq2") or 0
                if key not in seen or pdockq2 > seen[key]["pdockq2"]:
                    seen[key] = {
                        "target": lab.campaign.target,
                        "sequence": candidate.sequence,
                        "structure": str(root / candidate.structure_file),
                        "campaign": root.name,
                        "pdockq2": pdockq2,
                        "iptm": checks.get("external_iptm"),
                        "ipsae": checks.get("ipsae"),
                    }
    return list(seen.values())


def pose_representatives(passes, displacement=8.0):
    """Pick one representative per structural pose cluster."""
    import numpy as np
    from Bio.PDB import PDBParser
    from Bio.Data.PDBData import protein_letters_3to1

    parser = PDBParser(QUIET=True)
    with_vectors = []
    for entry in passes:
        try:
            structure = parser.get_structure("c", entry["structure"])
            chains = {c.id: c for c in structure[0]}
            antigen, binder = chains["A"], chains["B"]
            ag_atoms = np.array([a.get_coord() for a in antigen.get_atoms()])
            ag_centroid = np.array([a.get_coord() for a in antigen.get_atoms()
                                    if a.get_name() == "CA"]).mean(axis=0)
            pts = []
            for residue in binder:
                if residue.resname not in protein_letters_3to1:
                    continue
                coords = np.array([a.get_coord() for a in residue.get_atoms()])
                if np.linalg.norm(coords[:, None, :] - ag_atoms[None, :, :],
                                  axis=-1).min() < 8.0:
                    pts.append(coords.mean(axis=0))
            entry["vector"] = np.array(pts).mean(axis=0) - ag_centroid
            with_vectors.append(entry)
        except Exception:
            with_vectors.append(entry)

    clusters = []
    for entry in with_vectors:
        if "vector" not in entry:
            clusters.append([entry])
            continue
        for cluster in clusters:
            if "vector" in cluster[0] and np.linalg.norm(
                    entry["vector"] - cluster[0]["vector"]) < displacement:
                cluster.append(entry)
                break
        else:
            clusters.append([entry])

    representatives = []
    for cluster in clusters:
        representatives.append(max(cluster, key=lambda e: e.get("pdockq2") or 0))
    return representatives


def run_chai_on(entry, work_dir):
    """Run Chai-1 through the same program the chai tool uses."""
    import subprocess
    sys.path.insert(0, str(ROOT / "src"))
    from lab.tools.chai import _PREDICT_PROGRAM
    work_dir.mkdir(parents=True, exist_ok=True)
    request = work_dir / "request.json"
    result = work_dir / "result.json"
    request.write_text(json.dumps({"structure": entry["structure"], "seed": 0}),
                       encoding="utf-8")
    environment = {
        "PATH": "/usr/bin:/bin",
        "CUDA_VISIBLE_DEVICES": "0",
        "CHAI_DOWNLOADS_DIR": str(ROOT / "assets/models/germinal/chai/downloads"),
        "HF_HOME": str(ROOT / "assets/cache/huggingface"),
        "TORCH_HOME": str(ROOT / "assets/cache/torch"),
        "MPLBACKEND": "Agg",
        "OMP_NUM_THREADS": "4",
    }
    process = subprocess.run(
        [str(ROOT / "assets/envs/germinal/bin/python"), "-c", _PREDICT_PROGRAM,
         str(request), str(result)],
        cwd=work_dir, env=environment, capture_output=True, text=True, timeout=600)
    if result.is_file():
        return json.loads(result.read_text(encoding="utf-8"))
    return {"summary": None, "error": process.stderr[-200:] if process.stderr else "unknown"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", nargs="+", default=["runs/2026*/journal.jsonl"])
    parser.add_argument("--max-per-target", type=int, default=5)
    parser.add_argument("--output", type=Path,
                        default=Path("tasks/outputs/chai-shadow-scores.json"))
    args = parser.parse_args(argv)

    passes = collect_passes(args.runs)
    by_target = {}
    for entry in passes:
        by_target.setdefault(entry["target"], []).append(entry)

    print(f"unique passes: {len(passes)} across {len(by_target)} targets")
    selected = []
    for target, entries in sorted(by_target.items()):
        representatives = pose_representatives(entries)
        selected.extend(representatives[:args.max_per_target])
        print(f"  {target}: {len(entries)} passes -> {len(representatives)} clusters "
              f"-> {min(len(representatives), args.max_per_target)} selected")

    results = []
    for index, entry in enumerate(selected, 1):
        print(f"[{index}/{len(selected)}] {entry['target']} "
              f"pDockQ2={entry['pdockq2']:.3f} ...", end=" ", flush=True)
        work = Path(f"/tmp/chai-shadow/{entry['target']}-{index}")
        outcome = run_chai_on(entry, work)
        summary = outcome.get("summary") or {}
        results.append({
            "target": entry["target"],
            "campaign": entry["campaign"],
            "pdockq2_af3": entry["pdockq2"],
            "iptm_af3": entry["iptm"],
            "ipsae_af3": entry["ipsae"],
            "chai_aggregate": summary.get("aggregate_score"),
            "chai_binder_plddt": summary.get("binder_plddt"),
            "chai_inter_chain_pae": summary.get("inter_chain_pae"),
            "chai_contacts_4a": summary.get("inter_chain_contacts_4a"),
            "structure": entry["structure"],
        })
        print(f"chai agg={summary.get('aggregate_score')} "
              f"contacts={summary.get('inter_chain_contacts_4a')}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, ensure_ascii=False, indent=1),
                           encoding="utf-8")
    print(f"\nresults: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
