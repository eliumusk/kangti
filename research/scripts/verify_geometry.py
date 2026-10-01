"""Numerical controls for real Rosetta/contact metrics, separate from design runs."""
import argparse
from pathlib import Path

import numpy as np
from Bio.PDB import PDBIO, PDBParser
import pyrosetta as pr

from kangti.io import read_json, write_json
from kangti.scoring.metrics.germinal import calculate, interface_metrics, upstream


def main(root, output):
    output.mkdir(parents=True, exist_ok=False)
    target = read_json(root / "research/configs/targets/pdl1-kn035.json")["targets"][0]
    protocol = read_json(root / "research/configs/rewards/pdl1-live-v1.json")["measurement_protocol"]
    seed = root / target["structure_file"]
    pr.init(f'-mute all -constant_seed -jran {protocol["rosetta_seed"]}')
    source = upstream(root)
    values, details = calculate(root, seed, seed, target, protocol, output / "native")
    assert len(values) == 9 and values["sc_rmsd"] == 0.0
    assert values["binder_near_hotspot"] and values["cdr3_hotspot_contacts"] > 0
    assert values["clashes"] == 0 and values["percent_interface_cdr"] > 0.5

    def modified(name, transform):
        structure = PDBParser(QUIET=True).get_structure(name, seed)
        transform(structure[0])
        writer = PDBIO()
        writer.set_structure(structure)
        path = output / (name + ".pdb")
        writer.save(str(path))
        return path

    def translate(model):
        for atom in model["B"].get_atoms():
            atom.coord += np.array([100.0, 0.0, 0.0])

    separated = modified("separated-negative-control", translate)
    source.align_pdbs(str(seed), str(separated), "A", "A")
    translated_rmsd = source.unaligned_rmsd(str(seed), str(separated), "B", "B")
    assert abs(translated_rmsd - 100.0) <= 0.01, "Binder was improperly superimposed"
    negative, interface = interface_metrics(separated, source)
    assert not interface and negative["interface_hbonds"] == 0 and negative["interface_hydrophobicity"] == 0
    contacts = source.get_residue_contacts(str(separated), "A", "B", 6.0)
    assert not contacts

    def move_sidechain(model):
        model["B"][29]["OG"].coord += np.array([10.0, 0.0, 0.0])

    sidechain = modified("sidechain-rmsd-control", move_sidechain)
    source.align_pdbs(str(seed), str(sidechain), "A", "A")
    sidechain_rmsd = source.unaligned_rmsd(str(seed), str(sidechain), "B", "B")
    assert sidechain_rmsd > 0, "RMSD unexpectedly ignores sidechains"
    result = {"status": "passed", "native_nine_metrics": values, "native_geometry": details,
              "translated_binder_rmsd": translated_rmsd, "separated_interface": negative,
              "sidechain_only_rmsd": sidechain_rmsd,
              "scope": "Numerical controls, not AF3 predictions or experimental binding validation"}
    write_json(output / "verification.json", result)
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main(Path(__file__).resolve().parents[2], args.output)
