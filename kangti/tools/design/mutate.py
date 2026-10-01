"""Build a genuine local redesign pose from a sequence using Rosetta packing."""
import argparse
from pathlib import Path

from kangti.io import read_json, write_json


def build(task, sequence, output, seed):
    import pyrosetta as pr
    from pyrosetta.toolbox.mutants import mutate_residue
    context = read_json(task)
    target = context["target"]
    original = target["seed_binder_sequence"]
    if len(sequence) != len(original) or set(sequence) - set("ACDEFGHIKLMNPQRSTVWY"):
        raise ValueError("Pilot candidates must preserve the canonical seed length")
    changes = [(i + 1, a, b) for i, (a, b) in enumerate(zip(original, sequence)) if a != b]
    if not 1 <= len(changes) <= target["max_mutations"]:
        raise ValueError("Submit a genuine local variant within the fixed mutation budget")
    if any(i not in target["cdr_positions"] or a == "C" or b == "C" for i, a, b in changes):
        raise ValueError("Only CDR substitutions preserving existing cysteines are allowed")
    pr.init(f"-mute all -constant_seed -jran {seed}")
    pose = pr.pose_from_pdb(target["structure_path"])
    score = pr.get_fa_scorefxn()
    for position, before, after in changes:
        index = pose.pdb_info().pdb2pose("B", position)
        if not index or pose.residue(index).name1() != before:
            raise ValueError("Seed pose and requested sequence disagree")
        mutate_residue(pose, index, after, pack_radius=6.0, pack_scorefxn=score)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    pose.dump_pdb(str(output))
    evidence = {"sequence": sequence, "mutations": [f"{a}{i}{b}" for i, a, b in changes],
                "local_rosetta_energy": float(score(pose)), "seed": seed,
                "method": "PyRosetta mutate_residue with 6A local repacking on experimental complex",
                "pyrosetta": pr.version(), "independent_reward": False}
    write_json(output.with_suffix(".design.json"), evidence)
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", default="task.json")
    parser.add_argument("--sequence", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    print(build(args.task, args.sequence, args.output, args.seed))
