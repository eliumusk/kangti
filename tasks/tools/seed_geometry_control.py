"""Run the geometry half of reward on pristine seed complexes.

This is the first calibration slice: it asks whether a real, unmodified
seed complex can clear the eight geometry rules. It never runs AF3 and
never changes reward thresholds. ``sc_rmsd`` is trivially zero here
because the design and the prediction are the same PDB, so it is recorded
but excluded from the meaningful geometry count.
"""
import argparse
import csv
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from biology import rules
from biology.geometry import prediction_geometry
from settings import load_context
from utils import digest, file_hash, now, write_json


GEOMETRY_RULES = (
    "clashes",
    "interface_shape_comp",
    "interface_hbonds",
    "surface_hydrophobicity",
    "interface_hydrophobicity",
    "binder_near_hotspot",
    "cdr3_hotspot_contacts",
    "percent_interface_cdr",
)
TRIVIAL_RULE = "sc_rmsd"
_ROSETTA_READY = False


def prepare_environment(context):
    for key, value in (context["environment"] | context["toolbox"].get("environment", {})).items():
        os.environ[key] = value.format(root=ROOT)
    global _ROSETTA_READY
    if not _ROSETTA_READY:
        import pyrosetta as pr
        pr.init(f"-mute all -constant_seed -jran {context['reward']['measurement_protocol']['rosetta_seed']}")
        _ROSETTA_READY = True


def evaluate(reward, values):
    precision = reward.get("measurement_protocol", {}).get("metric_rounding_decimals")
    checks = {}
    for rule in reward["rules"]:
        name = rule["name"]
        if name == TRIVIAL_RULE:
            checks[name] = {"value": 0.0, "status": "pass", "trivial": True,
                            "reason": "design and prediction are the same seed PDB"}
            continue
        if name not in GEOMETRY_RULES:
            continue
        value = values.get(name)
        if value is None:
            checks[name] = {"value": None, "status": "unavailable"}
            continue
        passed = rules.passes(rule, value, precision)
        checks[name] = {"value": value, "status": "pass" if passed else "fail",
                        "op": rule["op"], "threshold": rule["threshold"]}
    for name in GEOMETRY_RULES:
        checks.setdefault(name, {"value": None, "status": "unavailable"})
    return checks


def run_one(target, output, site=None, force=False):
    context = load_context(target, output, site)
    prepare_environment(context)
    selected = context["target"]
    seed = Path(selected["structure_path"])
    target_dir = output / target
    geometry_dir = target_dir / "geometry"
    if geometry_dir.exists():
        if not force:
            raise FileExistsError(f"{geometry_dir} exists; pass --force to rebuild")
        shutil.rmtree(geometry_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    values, details = prediction_geometry(
        ROOT, seed, selected, context["reward"]["measurement_protocol"], geometry_dir)
    checks = evaluate(context["reward"], values)
    passed = [name for name in GEOMETRY_RULES if checks[name]["status"] == "pass"]
    failed = [name for name in GEOMETRY_RULES if checks[name]["status"] == "fail"]
    unavailable = [name for name in GEOMETRY_RULES if checks[name]["status"] == "unavailable"]
    result = {
        "target": target,
        "site": selected["id"],
        "seed_structure": str(seed.relative_to(ROOT)),
        "seed_sha256": file_hash(seed),
        "target_sha256": file_hash(ROOT / "targets" / target / "target.json"),
        "reward_sha256": digest(context["reward"]),
        "protocol_sha256": digest(context["reward"]["measurement_protocol"]),
        "evaluated_at": now(),
        "geometry_passed": len(passed),
        "geometry_total": len(GEOMETRY_RULES),
        "passed_rules": passed,
        "failed_rules": failed,
        "unavailable_rules": unavailable,
        "values": values,
        "checks": checks,
        "details": details,
        "note": "Geometry-only control; AF3/Stage I was not run. sc_rmsd is trivially 0 because design=seed.",
    }
    write_json(target_dir / "result.json", result)
    return result


def write_summary(output, results, args):
    arguments = {key: str(value) if isinstance(value, Path) else value for key, value in vars(args).items()}
    write_json(output / "summary.json", {"generated_at": now(), "arguments": arguments, "results": results})
    columns = ["target", "site", "geometry_passed", "geometry_total",
               "failed_rules", "unavailable_rules"]
    for name in GEOMETRY_RULES:
        columns.extend((f"value_{name}", f"status_{name}"))
    with (output / "summary.tsv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t")
        writer.writeheader()
        for result in results:
            row = {
                "target": result["target"],
                "site": result["site"],
                "geometry_passed": result["geometry_passed"],
                "geometry_total": result["geometry_total"],
                "failed_rules": ",".join(result["failed_rules"]),
                "unavailable_rules": ",".join(result["unavailable_rules"]),
            }
            for name in GEOMETRY_RULES:
                check = result["checks"][name]
                row[f"value_{name}"] = "" if check["value"] is None else check["value"]
                row[f"status_{name}"] = check["status"]
            writer.writerow(row)

    def show(value):
        return f"{value:.3f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)

    lines = [
        "# Seed geometry control",
        "",
        "Geometry-only run on unmodified `targets/*/seed-complex.pdb`; AF3 was not run.",
        "`sc_rmsd` is trivially 0 because the design and the prediction are the same PDB,",
        "so the meaningful count is out of the eight geometry rules.",
        "",
        "| target | site | passed | failed rules | interface_hydrophobicity | percent_interface_cdr | binder_near_hotspot | cdr3_hotspot_contacts |",
        "|---|---|---:|---|---:|---:|---|---:|",
    ]
    for result in results:
        checks = result["checks"]
        lines.append(
            f"| `{result['target']}` | `{result['site']}` | "
            f"{result['geometry_passed']}/{result['geometry_total']} | "
            f"{', '.join(result['failed_rules']) or '—'} | "
            f"{show(checks['interface_hydrophobicity']['value'])} | "
            f"{show(checks['percent_interface_cdr']['value'])} | "
            f"{show(checks['binder_near_hotspot']['value'])} | "
            f"{show(checks['cdr3_hotspot_contacts']['value'])} |")
    lines.extend([
        "",
        "Read this as a ceiling check, not as a binding assay. A real complex that fails a",
        "geometry rule is evidence that the rule is not a universal binding criterion for",
        "that target; it does not prove the complex is wrong.",
    ])
    (output / "summary.md").write_text("\n".join(lines) + "\n")


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--targets", nargs="+", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--site", help="Optional site id for a target with multiple sites")
    p.add_argument("--force", action="store_true", help="Rebuild geometry directories that already exist")
    p.add_argument("--skip-existing", action="store_true", help="Reuse result.json when present")
    p.add_argument("--no-summary", action="store_true", help="Skip summary files (for parallel batches)")
    return p


def main():
    args = parser().parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for target in args.targets:
        result_path = output / target / "result.json"
        error_path = output / target / "error.json"
        if args.skip_existing and (result_path.exists() or error_path.exists()):
            if result_path.exists():
                from utils import read_json
                results.append(read_json(result_path))
                print(f"{target}: reused {result_path}")
            else:
                print(f"{target}: skipped previous error")
            continue
        try:
            result = run_one(target, output, args.site, args.force)
        except Exception as exc:
            write_json(output / target / "error.json", {
                "target": target, "error": str(exc), "type": type(exc).__name__, "at": now(),
            })
            print(f"{target}: ERROR {exc}")
            continue
        results.append(result)
        print(f"{target}: {result['geometry_passed']}/{result['geometry_total']} "
              f"failed={','.join(result['failed_rules']) or '-'}")
    if not args.no_summary:
        write_summary(output, results, args)
        print(f"Wrote {output / 'summary.md'}")
    return 0 if results else 1


if __name__ == "__main__":
    raise SystemExit(main())
