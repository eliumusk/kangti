"""Prepare traceable cytokine targets and explicitly hypothetical VHH poses.

Offline: source downloads live in data/targets/<antigen>/sources. No prediction,
sequence optimization or Reward scores are used to place the starting scaffold.
"""
import copy
import json
from pathlib import Path

import numpy as np
from Bio.PDB import PDBIO, PDBParser, NeighborSearch
from Bio.PDB.Structure import Structure
from Bio.PDB.Model import Model
from Bio.PDB.Chain import Chain
from Bio.PDB.Residue import Residue
from Bio.Data.PDBData import protein_letters_3to1

from kangti.io import write_json
from kangti.records.inputs import file_hash


def normalize(chain, positions=None):
    result = Chain("A")
    mapping = []
    for residue in chain:
        if residue.id[0] != " " or residue.resname not in protein_letters_3to1:
            continue
        if positions is not None and residue.id[1] not in positions:
            continue
        clean = Residue((" ", len(mapping) + 1, " "), residue.resname, " ")
        for atom in residue:
            if atom.is_disordered():
                atom = sorted(atom.disordered_get_list(), key=lambda a: (-(a.occupancy or 0), a.altloc))[0]
            atom = atom.copy()
            atom.set_altloc(" ")
            atom.disordered_flag = 0
            clean.add(atom)
        if not {"N", "CA", "C", "O"}.issubset(clean.child_dict):
            raise ValueError("Target has incomplete backbone")
        result.add(clean)
        mapping.append({"position": len(mapping) + 1, "source_chain": chain.id,
                        "source_residue": residue.id[1], "amino_acid": protein_letters_3to1[residue.resname]})
    return result, mapping


def write_structure(path, *chains):
    structure = Structure("prepared")
    model = Model(0)
    structure.add(model)
    for chain in chains:
        model.add(copy.deepcopy(chain))
    writer = PDBIO()
    writer.set_structure(structure)
    writer.save(str(path))


def rotation(axis, angle):
    axis = axis / np.linalg.norm(axis)
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * (k @ k)


def initial_pose(target, scaffold, hotspots, cdr3):
    """Rigidly orient the intact scaffold; select a nonclashing contact pose."""
    b = copy.deepcopy(scaffold)
    b.id = "B"
    paratope = np.mean([b[i]["CA"].coord for i in cdr3], axis=0)
    framework = np.mean([r["CA"].coord for r in b if r.id[1] not in cdr3], axis=0)
    patch = np.mean([target[i]["CA"].coord for i in hotspots], axis=0)
    center = np.mean([r["CA"].coord for r in target], axis=0)
    outward = patch - center
    outward /= np.linalg.norm(outward)
    facing = paratope - framework
    facing /= np.linalg.norm(facing)
    cross = np.cross(facing, -outward)
    cosine = np.clip(np.dot(facing, -outward), -1, 1)
    if np.linalg.norm(cross) < 1e-7:
        align = np.eye(3) if cosine > 0 else rotation(np.cross(facing, [1, 0, 0]), np.pi)
    else:
        align = rotation(cross, np.arccos(cosine))
    atoms = list(b.get_atoms())
    coords = np.array([a.coord for a in atoms])
    tree = NeighborSearch([a for a in target.get_atoms() if a.element != "H"])
    best = None
    # A fixed coarse pose grid supplies an initial condition, not binding evidence.
    for degrees in range(0, 360, 30):
        matrix = rotation(outward, np.deg2rad(degrees)) @ align
        oriented = (coords - paratope) @ matrix.T
        for gap in np.arange(2.0, 22.1, 1.0):
            trial = oriented + patch + gap * outward
            clashes = sum(bool(tree.search(c, 2.3)) for c in trial)
            if clashes:
                continue
            contacts = sum(bool(tree.search(c, 5.3)) for a, c in zip(atoms, trial)
                           if a.parent.id[1] in cdr3)
            rank = (contacts, -float(gap), -degrees)
            if best is None or rank > best[0]:
                best = (rank, trial, degrees, float(gap))
    if best is None or best[0][0] == 0:
        raise ValueError("No nonclashing initial CDR3 contact pose found")
    for atom, coord in zip(atoms, best[1]):
        atom.set_coord(coord)
    return b, {"method": "rigid scaffold placement on fixed hotspot surface; coarse rotation/offset grid",
               "rotation_degrees": best[2], "radial_offset_angstrom": best[3],
               "cdr3_atoms_within_5_3A": best[0][0], "atom_clashes_under_2_3A": 0,
               "binding_evidence": False, "reward_used": False}


def prepare(root, antigens=("il3", "il20")):
    parser = PDBParser(QUIET=True)
    reference = json.loads((root / "configs/targets/pdl1.json").read_text())["targets"][0]
    scaffold = parser.get_structure("kn035", root / reference["structure_file"])[0]["B"]
    targets = []
    definitions = [
        ("il3", "germinal-il3.pdb", "A", None, "il3-germinal-site", [23, 25, 26, 31, 40, 104], None),
        ("il20", "4DOH.pdb", "A", set(range(25, 177)), "il20-il20ra-site", [36, 39, 43], "R"),
        ("il20", "4DOH.pdb", "A", set(range(25, 177)), "il20-il20rb-site", [83, 86, 90], "B"),
        ("il4", "1IAR.pdb", "A", None, "il4-il4ra-site", [9, 81, 85, 88], "B"),
    ]
    for antigen, filename, chain, positions, target_id, hotspots, receptor_chain in definitions:
        if antigen not in antigens:
            continue
        base = root / "data/targets" / antigen
        original = parser.get_structure(antigen, base / "sources" / filename)[0]
        target, mapping = normalize(original[chain], positions)
        sequence = "".join(row["amino_acid"] for row in mapping)
        uniprot = json.loads((base / "sources/uniprot.json").read_text())
        start = uniprot["sequence"]["value"].find(sequence)
        if start < 0:
            raise ValueError("Construct is not a contiguous canonical UniProt segment")
        for row in mapping:
            row["uniprot_position"] = start + row["position"]
        for left, right in zip(list(target), list(target)[1:]):
            distance = float(np.linalg.norm(left["C"].coord - right["N"].coord))
            if not 1.1 < distance < 1.7:
                raise ValueError(f"Broken target backbone at {left.id}: {distance}")
        (base / "antigen.fasta").write_text(f">{antigen}|{uniprot['primaryAccession']}|{start+1}-{start+len(sequence)}\n{sequence}\n")
        write_structure(base / "target.pdb", target)
        binder, placement = initial_pose(target, scaffold, hotspots, reference["cdr3_positions"])
        seed = base / (target_id + "-initial.pdb")
        write_structure(seed, target, binder)
        contact_evidence = []
        if receptor_chain:
            tree = NeighborSearch(list(original[receptor_chain].get_atoms()))
            for pos in hotspots:
                residue = target[pos]
                distances = [float(np.linalg.norm(a.coord-b.coord)) for a in residue for b in tree.search(a.coord, 4.5)]
                if not distances:
                    raise ValueError("Declared receptor-interface hotspot has no experimental contact")
                contact_evidence.append({**mapping[pos-1], "receptor_chain": receptor_chain,
                                         "minimum_heavy_atom_distance": min(distances)})
        evidence = {"antigen": antigen, "uniprot": uniprot["primaryAccession"],
            "construct_uniprot_start": start+1, "construct_uniprot_end": start+len(sequence),
            "sequence": sequence, "source_sha256": file_hash(base / "sources" / filename),
            "target_sha256": file_hash(base / "target.pdb"), "residue_mapping": mapping,
            "hotspots": hotspots, "receptor_contacts": contact_evidence,
            "hotspot_source": f"{Path(filename).stem} experimental receptor contact" if receptor_chain else "pinned Germinal configs/target/il3.yaml",
            "structure_origin": f"experimental {Path(filename).stem} chain {chain}" if receptor_chain else "pinned Germinal target PDB; experimental provenance not asserted",
            "seed_scaffold_source": reference["structure_file"], "seed_pose": placement,
            "seed_sha256": file_hash(seed), "prepared_seed_is_known_binder": False}
        write_json(base / (target_id + "-provenance.json"), evidence)
        config = {"id": target_id, "antigen_id": antigen, "name": target_id,
            "task_mode": "autonomous_vhh_pipeline_exploration",
            "sequence_file": str((base / "antigen.fasta").relative_to(root)),
            "structure_file": str(seed.relative_to(root)), "chain_sequences": {"A": sequence},
            "binder_chain": "B", "seed_binder_sequence": reference["seed_binder_sequence"],
            "cdr_positions": reference["cdr_positions"], "cdr3_positions": reference["cdr3_positions"],
            "hotspot_chain": "A", "hotspots": hotspots,
            "input_provenance": {k: v for k, v in evidence.items() if k not in ("residue_mapping", "sequence")},
            "constraints": "Fixed antigen A sequence and hotspot patch. Submit a canonical single IMGT-numberable VHH B in a complete A/B design. Initial B is only a rigidly placed KN035 scaffold, NOT a known binder to this antigen. Independently explore sequence, backbone and pose; optional starting scaffold; no fixed mutation count or CDR-only restriction. Do not claim positive-control status or optimize coordinates against an AF3 answer to game sc_rmsd."}
        targets.append(config)
    for antigen in antigens:
        write_json(root / "configs/targets" / (antigen + ".json"), {"targets": [t for t in targets if t["antigen_id"] == antigen]})
    return targets


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--antigen", choices=("il3", "il20", "il4"), action="append")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    print(json.dumps([{k: t[k] for k in ("id", "hotspots", "structure_file")} for t in prepare(root, args.antigen or ("il3", "il20"))], indent=2))
