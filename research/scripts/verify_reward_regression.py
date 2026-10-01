"""Recompute all 15 metrics from archived known-binder artifacts, without an LLM.

This verifies calculation stability, not that the known binder passes the
prediction/filter protocol. Fresh prediction is a separate toolbox probe.
"""
import argparse
from pathlib import Path

import numpy as np
import pyrosetta as pr

from kangti.records.inputs import file_hash
from kangti.io import read_json, write_json
from kangti.scoring.metrics.af3 import confidence_metrics
from kangti.scoring.metrics.germinal import calculate
from kangti.scoring.metrics.ipsae import calculate as ipsae


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="runs/known-binder-control-20260929")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    source, output = root / args.source, root / args.output
    output.mkdir(parents=True, exist_ok=False)
    request = read_json(source / "request.json")
    cfg, target, protocol = request["calculator"], request["target"], request["reward"]["measurement_protocol"]
    relocated = read_json(root / "configs/environments/biology.json")["calculator"]["ipsae"]
    if (relocated["script"]["sha256"] != cfg["ipsae"]["script"]["sha256"] or
        any(relocated[k] != cfg["ipsae"][k] for k in ("pae_cutoff", "distance_cutoff"))):
        raise ValueError("Archived regression requires the same ipSAE implementation and cutoffs")
    base = source / "af3/output/candidate"
    paths = {"structure": base / "candidate_model.cif", "full_data": base / "candidate_confidences.json",
             "summary": base / "candidate_summary_confidences.json"}
    full = read_json(paths["full_data"])
    values, missing = confidence_metrics(full, read_json(paths["summary"]))
    if missing:
        raise ValueError(missing)
    pair, _ = ipsae(root, relocated, paths, output / "ipsae", "A", "B")
    values.update(pair)
    pr.init(f"-mute all -constant_seed -jran {protocol['rosetta_seed']}")
    structural, details = calculate(root, root / target["structure_file"], source / "prediction.pdb",
                                    target, protocol, output / "geometry")
    values.update(structural)
    expected = read_json(source / "metrics.json")["candidates"][0]["metrics"]
    differences = {name: {"expected": expected[name], "actual": value} for name, value in values.items()
                   if abs(value - expected[name]) > 1e-6}
    if set(values) != set(expected):
        raise ValueError("Metric set changed")
    chains = np.asarray(full["atom_chain_ids"])
    confidence = np.asarray(full["atom_plddts"])
    report = {"status": "passed" if not differences else "failed", "scope": "All 15 archived-artifact calculations; not experimental calibration",
              "expected_known_binder_passes": False, "metrics": values, "differences": differences,
              "chain_mean_plddt_0_100": {c: float(confidence[chains == c].mean()) for c in sorted(set(chains))},
              "source_sha256": {str(p.relative_to(root)): file_hash(p) for p in [*paths.values(), source / "prediction.pdb", source / "request.json", source / "metrics.json"]}}
    write_json(output / "verification.json", report)
    print(report)
    return 0 if not differences else 1


if __name__ == "__main__":
    raise SystemExit(main())
