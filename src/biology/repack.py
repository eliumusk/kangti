"""Optional Rosetta tool, without prescribing the agent's search strategy."""
from pathlib import Path

from kernel.utils import sequence_changes, write_json
from biology.structures import pdb_sequences


def build(source, sequence, output, seed):
    import pyrosetta as pr
    from pyrosetta.toolbox.mutants import mutate_residue
    original = pdb_sequences(source)["B"]
    if len(sequence) != len(original) or set(sequence) - set("ACDEFGHIKLMNPQRSTVWY"):
        raise ValueError("Rosetta repack requires the source backbone length; use another builder for length changes")
    pr.init(f"-mute all -constant_seed -jran {seed}")
    pose = pr.pose_from_pdb(str(source))
    score = pr.get_fa_scorefxn()
    changes = sequence_changes(original, sequence)
    # Rosetta's packing task protects disulfide cysteines, so a requested Cys
    # mutation can otherwise silently leave the original residue in the PDB.
    # Break only bonds whose endpoint is explicitly changed by this sequence.
    for position, before, after in changes:
        index = pose.pdb_info().pdb2pose("B", position)
        if not index:
            raise ValueError(f"Binder residue B:{position} is missing from the source backbone")
        if before == "C" and after != "C" and pose.residue(index).has_variant_type(pr.rosetta.core.chemical.DISULFIDE):
            conformation = pose.conformation()
            partner = pr.rosetta.core.conformation.get_disulf_partner(conformation, index)
            pr.rosetta.core.conformation.break_disulfide(conformation, index, partner)
    for position, before, after in changes:
        index = pose.pdb_info().pdb2pose("B", position)
        mutate_residue(pose, index, after, pack_radius=6.0, pack_scorefxn=score)
    pose.dump_pdb(str(output))
    actual = pdb_sequences(output)
    if actual.get("B") != sequence or actual.get("A") != pdb_sequences(source).get("A"):
        raise RuntimeError("Rosetta repack output differs from the requested binder or source antigen sequence")
    result = {"structure_file": str(output), "sequence": sequence, "seed": seed,
              "method": "PyRosetta mutate_residue, 6A repack", "mutations": [f"{a}{i}{b}" for i, a, b in changes],
              "local_rosetta_energy": float(score(pose)), "independent_reward": False}
    write_json(Path(output).with_suffix(".design.json"), result)
    return result
