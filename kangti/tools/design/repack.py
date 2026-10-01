"""Optional Rosetta tool, without prescribing the agent's search strategy."""
from pathlib import Path

from kangti.io import write_json
from kangti.scoring.metrics.structures import pdb_sequences


def build(source, sequence, output, seed):
    import pyrosetta as pr
    from pyrosetta.toolbox.mutants import mutate_residue
    original = pdb_sequences(source)["B"]
    if len(sequence) != len(original) or set(sequence) - set("ACDEFGHIKLMNPQRSTVWY"):
        raise ValueError("Rosetta repack requires the source backbone length; use another builder for length changes")
    pr.init(f"-mute all -constant_seed -jran {seed}")
    pose = pr.pose_from_pdb(str(source))
    score = pr.get_fa_scorefxn()
    changes = [(i, a, b) for i, (a, b) in enumerate(zip(original, sequence), 1) if a != b]
    for position, before, after in changes:
        index = pose.pdb_info().pdb2pose("B", position)
        mutate_residue(pose, index, after, pack_radius=6.0, pack_scorefxn=score)
    pose.dump_pdb(str(output))
    result = {"structure_file": str(output), "sequence": sequence, "seed": seed,
              "method": "PyRosetta mutate_residue, 6A repack", "mutations": [f"{a}{i}{b}" for i, a, b in changes],
              "local_rosetta_energy": float(score(pose)), "independent_reward": False}
    write_json(Path(output).with_suffix(".design.json"), result)
    return result
