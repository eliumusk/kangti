"""Measure Rosetta InterfaceAnalyzer energies on Adaptyv AF3 poses.

Calibration-only: never changes ``reward.json`` or ``targets/``.  This is the
dG arm used in ``tasks/reports/calibration-signals-20261018.md``.
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


def measure(entry, stage1, output):
    import pyrosetta as pr
    from biology.predict import selected_artifacts
    from biology.structures import cif_to_pdb
    from settings import load_context
    import biology.geometry as geometry

    name = entry["id"]
    directory = output / name
    path = directory / "dg.json"
    if path.exists():
        return json.loads(path.read_text())
    directory.mkdir(parents=True, exist_ok=True)
    context = load_context("pdl1", directory)
    protocol = context["reward"]["measurement_protocol"]
    paths, _ = selected_artifacts(stage1 / name / "af3-output" / "seed", protocol, "seed")
    prediction = directory / "prediction.pdb"
    cif_to_pdb(paths["structure"], prediction, drop_zero=False)
    source = geometry.upstream(ROOT)
    pr.init("-mute all")
    pr.rosetta.numeric.random.rg().set_seed(protocol["rosetta_seed"])
    relaxed = directory / "relaxed.pdb"
    source.pr_relax(str(prediction), str(relaxed))
    pose = pr.pose_from_pdb(str(relaxed))
    iam = pr.rosetta.protocols.analysis.InterfaceAnalyzerMover()
    partners = pr.rosetta.core.pose.DockingPartners.docking_partners_from_string("A_B")
    iam.set_interface(partners)
    iam.set_scorefunction(pr.get_fa_scorefxn())
    iam.set_compute_packstat(True)
    iam.set_compute_interface_energy(True)
    iam.set_calc_dSASA(True)
    iam.set_calc_hbond_sasaE(True)
    iam.set_compute_interface_sc(True)
    iam.set_pack_separated(True)
    iam.apply(pose)
    data = iam.get_all_data()

    def value(name):
        item = getattr(data, name)
        return float(item[1]) if hasattr(item, "__len__") else float(item)

    result = {"id": name, "adaptyv_target": entry["adaptyv_target"], "label": entry["label"],
              "dG": value("dG"), "dG_dSASA_ratio": value("dG_dSASA_ratio"),
              "crossterm_interface_energy": value("crossterm_interface_energy"),
              "crossterm_interface_energy_dSASA_ratio": value("crossterm_interface_energy_dSASA_ratio"),
              "hbond_E_fraction": value("hbond_E_fraction"), "interface_hbonds": value("interface_hbonds"),
              "sc_value": value("sc_value"), "dSASA": value("dSASA"), "delta_unsat_hbonds": value("delta_unsat_hbonds")}
    path.write_text(json.dumps(result, indent=2) + "\n")
    return result


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, default=Path("calibration/data/adaptyv-nano-20261018/manifest.json"))
    p.add_argument("--stage1", type=Path, required=True, help="Stage I output directory containing <id>/af3-output")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--adaptyv-targets", nargs="+")
    p.add_argument("--labels", nargs="+", choices=("true", "false"))
    p.add_argument("--workers", type=int, default=16)
    return p


def main():
    args = parser().parse_args()
    manifest = json.loads((ROOT / args.manifest).read_text() if not args.manifest.is_absolute() else args.manifest.read_text())
    stage1 = args.stage1 if args.stage1.is_absolute() else ROOT / args.stage1
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    entries = list(manifest["entries"])
    if args.adaptyv_targets:
        entries = [e for e in entries if e["adaptyv_target"] in args.adaptyv_targets]
    if args.labels:
        entries = [e for e in entries if e["label"] in args.labels]
    results = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(measure, e, stage1, output): e for e in entries}
        for future in as_completed(futures):
            entry = futures[future]
            try:
                results.append(future.result())
                print(f"{entry['id']}: ok", flush=True)
            except Exception as exc:
                print(f"{entry['id']}: ERROR {exc}", flush=True)
    (output / "summary.json").write_text(json.dumps({"results": results}, indent=2) + "\n")
    print(f"Wrote {output / 'summary.json'}")
    return 0 if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
