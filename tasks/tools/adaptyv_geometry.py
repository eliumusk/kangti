"""Run the nine geometry rules on Adaptyv designs and their AF3 predictions.

The design pose comes from the BoltzGen CIF; the prediction comes from a prior
``adaptyv_stage1.py`` run.  Hotspots are the target residues in contact with
the binder in the design pose -- a declared, pose-derived proxy, not an
experimental epitope annotation.

Calibration-only.  It does not change ``reward.json`` or ``targets/``.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
from Bio.PDB import Chain, MMCIFParser, Model, PDBIO, Residue, Structure  # noqa: E402
from Bio.Data.PDBData import protein_letters_3to1  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

from biology import rules  # noqa: E402
from biology.geometry import calculate as geometry_calculate  # noqa: E402
from biology.numbering import number_sequence  # noqa: E402
from biology.predict import selected_artifacts  # noqa: E402
from settings import load_context  # noqa: E402
from utils import read_json, write_json  # noqa: E402

GEOMETRY = ("sc_rmsd", "clashes", "binder_near_hotspot", "cdr3_hotspot_contacts",
            "percent_interface_cdr", "interface_shape_comp", "interface_hbonds",
            "surface_hydrophobicity", "interface_hydrophobicity")
CHAIN_IDS = ("A", "B")


def chain_residues(structure, chain_id):
    residues = []
    for residue in structure[0][chain_id]:
        if residue.id[0] != " " or residue.resname not in protein_letters_3to1:
            continue
        residues.append(residue)
    return residues


def sequence_of(residues):
    return "".join(protein_letters_3to1[residue.resname] for residue in residues)


def heavy_atoms(residue):
    atoms = []
    for atom in residue:
        if atom.element in ("H", "D"):
            continue
        coordinate = atom.get_vector()
        if coordinate[0] == 0 and coordinate[1] == 0 and coordinate[2] == 0:
            continue
        atoms.append(atom)
    return atoms


def normalized_chain(residues, chain_id):
    chain = Chain.Chain(chain_id)
    for index, source in enumerate(residues, 1):
        residue = Residue.Residue((" ", index, " "), source.resname, " ")
        for atom in heavy_atoms(source):
            copy = atom.copy()
            copy.set_altloc(" ")
            copy.disordered_flag = 0
            residue.add(copy)
        chain.add(residue)
    return chain


def design_pdb(entry, directory):
    parser = MMCIFParser(QUIET=True, auth_chains=False, auth_residues=False)
    structure = parser.get_structure("design", str(ROOT / entry["structure"]))
    chains = {chain.id: chain_residues(structure, chain.id) for chain in structure[0]}
    if len(chains) != 2:
        raise ValueError(f"{entry['id']}: expected two chains in design CIF")
    binder_chain = next((chain_id for chain_id, residues in chains.items()
                         if sequence_of(residues) == entry["binder_sequence"]), None)
    if binder_chain is None:
        raise ValueError(f"{entry['id']}: binder sequence not found in design CIF")
    target_chain = next(chain_id for chain_id in chains if chain_id != binder_chain)
    target_residues, binder_residues = chains[target_chain], chains[binder_chain]

    binder_coordinates = np.array([atom.coord for residue in binder_residues for atom in heavy_atoms(residue)])
    tree = cKDTree(binder_coordinates)
    hotspots = []
    for index, residue in enumerate(target_residues, 1):
        coordinates = np.array([atom.coord for atom in heavy_atoms(residue)])
        if coordinates.size and tree.query(coordinates, k=1)[0].min() <= 5.0:
            hotspots.append(index)

    output = Structure.Structure("design")
    model = Model.Model(0)
    model.add(normalized_chain(target_residues, "A"))
    model.add(normalized_chain(binder_residues, "B"))
    output.add(model)
    path = directory / "design.pdb"
    writer = PDBIO()
    writer.set_structure(output)
    writer.save(str(path))
    return path, hotspots, len(target_residues), len(binder_residues)


def run_entry(entry, result, output, force, stage1_root):
    directory = output / result["arm"] / entry["id"]
    path = directory / "geometry.json"
    if path.exists() and not force:
        return read_json(path)
    directory.mkdir(parents=True, exist_ok=True)
    context = load_context(entry.get("panel_target") or "pdl1", directory)
    protocol = context["reward"]["measurement_protocol"]
    design, hotspots, target_length, binder_length = design_pdb(entry, directory)

    prediction_source = (stage1_root / result["arm"] / entry["id"] / "af3-output").resolve()
    # Reuse the exact AF3 sample selected by Stage I rather than re-running prediction.
    paths, ranking = selected_artifacts(prediction_source / "seed", protocol, "seed")
    from biology.structures import cif_to_pdb
    prediction = directory / "prediction.pdb"
    cif_to_pdb(paths["structure"], prediction, drop_zero=False)
    annotation = number_sequence(ROOT, context["toolbox"], entry["binder_sequence"], directory)
    target = {
        "binder_chain": "B",
        "chain_sequences": {"A": entry["target_sequence"]},
        "hotspots": hotspots,
        "cdr_positions": annotation["cdr_positions"],
        "cdr3_positions": annotation["cdr3_positions"],
    }
    values, details = geometry_calculate(ROOT, design, prediction, target, protocol, directory / "geometry")
    checks = {rule["name"]: rule for rule in context["reward"]["rules"]}
    precision = protocol["metric_rounding_decimals"]
    failed = [name for name in GEOMETRY if not rules.passes(checks[name], values.get(name), precision)]
    record = {
        "id": entry["id"],
        "adaptyv_target": entry["adaptyv_target"],
        "panel_target": entry.get("panel_target") or entry["adaptyv_target"],
        "label": entry["label"],
        "arm": result["arm"],
        "stage1_status": result["status"],
        "metrics": values,
        "failed_rules": failed,
        "status": "pass" if not failed else "fail",
        "hotspots": hotspots,
        "target_length": target_length,
        "binder_length": binder_length,
        "af3_model": str(paths["structure"]),
        "selected_rank": ranking,
        "cdr_positions": annotation["cdr_positions"],
        "cdr3_positions": annotation["cdr3_positions"],
        "details": details,
    }
    write_json(path, record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path,
                        default=Path("calibration/data/adaptyv-nano-20261018/manifest.json"))
    parser.add_argument("--stage1", type=Path,
                        default=Path("tasks/outputs/adaptyv-stage1-20261018"))
    parser.add_argument("--arm", default="no_binder_msa")
    parser.add_argument("--ids", nargs="+")
    parser.add_argument("--only-stage1-pass", action="store_true")
    parser.add_argument("--output", type=Path,
                        default=Path("tasks/outputs/adaptyv-geometry-20261018"))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    manifest = read_json(ROOT / args.manifest if not args.manifest.is_absolute() else args.manifest)
    entries = {entry["id"]: entry for entry in manifest["entries"]}
    stage1_root = ROOT / args.stage1 if not args.stage1.is_absolute() else args.stage1
    results = []
    for path in sorted((stage1_root / args.arm).glob("*/result.json")):
        result = read_json(path)
        if args.ids and result["id"] not in args.ids:
            continue
        if args.only_stage1_pass and result["status"] != "pass":
            continue
        results.append(result)
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    if results:
        import pyrosetta as pr
        protocol = load_context(entries[results[0]["id"]].get("panel_target") or "pdl1", output)["reward"]["measurement_protocol"]
        pr.init(f"-mute all -constant_seed -jran {protocol['rosetta_seed']}")
    records = []
    for result in results:
        try:
            records.append(run_entry(entries[result["id"]], result, output, args.force, stage1_root))
            print(f"{result['id']}: {records[-1]['status']} {records[-1]['failed_rules']}", flush=True)
        except Exception as exc:
            write_json(output / result["arm"] / result["id"] / "error.json", {"error": str(exc)})
            print(f"{result['id']}: ERROR {exc}", flush=True)
    write_json(output / "summary.json", {"records": records})
    lines = ["# Adaptyv geometry calibration", "",
             f"Arm `{args.arm}`; design pose from BoltzGen CIF, prediction from AF3.",
             "", "| id | target | label | Stage I | geometry | failed geometry rules | sc_rmsd | hbonds | shape_comp | surf_hydro | int_hydro |", "|---|---|---|---|---|---|---:|---:|---:|---:|---:|"]
    for record in sorted(records, key=lambda item: (item["adaptyv_target"], item["id"])):
        metrics = record["metrics"]
        lines.append(f"| `{record['id']}` | `{record['adaptyv_target']}` | {record['label']} | {record['stage1_status']} | "
                     f"{record['status']} | {', '.join(record['failed_rules']) or '—'} | "
                     f"{metrics['sc_rmsd']:.2f} | {metrics['interface_hbonds']:.1f} | {metrics['interface_shape_comp']:.2f} | "
                     f"{metrics['surface_hydrophobicity']:.2f} | {metrics['interface_hydrophobicity']:.1f} |")
    (output / "summary.md").write_text("\n".join(lines) + "\n")
    print(f"Wrote {output / 'summary.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
