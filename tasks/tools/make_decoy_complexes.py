"""Build same-target, same-epitope decoy complexes for calibration.

For each true-seed target, keep the experimental target chain and replace the
known binder with an unrelated VHH scaffold placed rigidly on the observed
epitope. These are computational negatives, not experimentally verified
non-binders, and they live under ``calibration/`` only.
"""
import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from Bio.PDB import PDBParser
from Bio.Data.PDBData import protein_letters_3to1

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "targets/_prep"))

from prepare_panel import canonical, chain, normalized, place, seq, write_pdb  # noqa: E402

TRUE_SEED_KINDS = {
    "experimental_cognate_complex",
    "experimental_cognate_single_domain_complex",
    "predicted_complex_measured_binder",
    "cognate_vhh_pose_transferred",
    "cognate_vhh_on_cropped_domain",
}
SCAFFOLDS = {"7D12": "egfr", "VHH2": "cd47"}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def true_targets():
    for provenance in sorted((ROOT / "targets").glob("*/provenance.json")):
        kind = json.loads(provenance.read_text()).get("seed_kind")
        if kind in TRUE_SEED_KINDS:
            yield provenance.parent.name, kind


def interface_positions(seed_pdb, cutoff=4.5):
    structure = PDBParser(QUIET=True).get_structure("seed", str(seed_pdb))[0]
    target = [residue for residue in structure["A"] if residue.id[0] == " "]
    binder = [residue for residue in structure["B"] if residue.id[0] == " "]
    binder_xyz = np.array([atom.coord for residue in binder for atom in residue
                           if atom.element not in ("H", "D")])
    selected = []
    for residue in target:
        xyz = np.array([atom.coord for atom in residue if atom.element not in ("H", "D")])
        distance = float(np.linalg.norm(xyz[:, None, :] - binder_xyz[None, :, :], axis=2).min())
        if distance <= cutoff:
            selected.append((residue.id[1], protein_letters_3to1[residue.resname], round(distance, 3)))
    if len(selected) < 3:
        raise ValueError(f"only {len(selected)} interface residues at {cutoff} A")
    return selected


def scaffold(name):
    source = ROOT / "targets" / SCAFFOLDS[name] / "seed-complex.pdb"
    specification = json.loads((ROOT / "targets" / SCAFFOLDS[name] / "target.json").read_text())["targets"][0]
    binder = normalized(canonical(chain(source, "B")), "B")
    if seq(canonical(binder)) != specification["seed_binder_sequence"]:
        raise ValueError(f"{name}: scaffold sequence differs from its registered target")
    return binder, specification


def build(target, seed_pdb, output):
    folder = output / target
    folder.mkdir(parents=True, exist_ok=True)
    target_chain = normalized(canonical(chain(seed_pdb, "A")), "A")
    contacts = interface_positions(seed_pdb)
    positions = [item[0] for item in contacts]
    records = []
    errors = []
    for name in SCAFFOLDS:
        binder, specification = scaffold(name)
        try:
            pose = place(target_chain, copy.deepcopy(binder), positions,
                         specification["cdr3_positions"])
        except Exception as exc:
            errors.append({"scaffold": name, "error": str(exc)})
            continue
        pose["anchor_positions"] = positions
        path = folder / f"{name}-decoy.pdb"
        write_pdb(path, target_chain, binder)
        record = {
            "target": target,
            "scaffold": name,
            "scaffold_source_target": SCAFFOLDS[name],
            "scaffold_sequence": specification["seed_binder_sequence"],
            "target_sequence": seq(canonical(target_chain)),
            "interface_positions": positions,
            "interface_contacts": contacts,
            "pose": pose,
            "seed_complex": str(seed_pdb.relative_to(ROOT)),
            "seed_complex_sha256": sha256(seed_pdb),
            "structure": str(path.relative_to(ROOT)),
            "structure_sha256": sha256(path),
            "label": "computational_negative_same_epitope_unrelated_scaffold",
            "binding_evidence": False,
            "limitations": "Rigid scaffold placement on the observed epitope; no AF3 or sequence optimization. It is a negative-control hypothesis, not an experimentally confirmed non-binder.",
        }
        save(folder / f"{name}-decoy.json", record)
        records.append({"scaffold": name, "structure": str(path.relative_to(ROOT)), "contacts": len(contacts)})
    save(folder / "summary.json", {"target": target, "decoys": records, "errors": errors})
    if not records:
        raise ValueError(f"{target}: no decoy placement succeeded")
    return {"target": target, "decoys": records, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--targets", nargs="+")
    parser.add_argument("--output", type=Path, default=Path("calibration/data/decoy-complexes-20261018"))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    available = dict(true_targets())
    requested = args.targets or sorted(available)
    results = []
    for target in requested:
        if target not in available:
            raise SystemExit(f"{target}: not a true-seed target")
        summary = output / target / "summary.json"
        if summary.exists() and not args.force:
            results.append(json.loads(summary.read_text()))
            print(f"{target}: reused", flush=True)
            continue
        result = build(target, ROOT / "targets" / target / "seed-complex.pdb", output)
        results.append(result)
        print(f"{target}: {[item['scaffold'] for item in result['decoys']]}", flush=True)
    save(output / "manifest.json", {"targets": [item["target"] for item in results], "results": results})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
