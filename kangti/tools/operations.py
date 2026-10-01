"""Built-in scientific tool adapters. No campaign or agent decisions."""
import os
from pathlib import Path
from kangti.io import inside, read_json, safe_id, write_json
from kangti.runtime.process import run_process
from kangti.tools.registry import catalog

def af3_environment(context):
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.update({k: v.format(root=context["root"]) for k, v in context["calculator"]["af3_environment"].items()})
    env["JAX_PLATFORMS"] = "cuda"
    return env

def sample(context, args, directory):
    from kangti.tools.design.mpnn import sample
    return sample(context, args, directory)


def inspect(context, args, directory):
    workspace = Path(context["workspace"])
    from kangti.scoring.metrics.structures import pdb_sequences
    return {"chain_sequences": pdb_sequences(inside(workspace, args["structure"]))}


def number(context, args, directory):
    root = Path(context["root"])
    from kangti.scoring.metrics.numbering import number_sequence
    return number_sequence(root, context["toolbox"], args["sequence"], directory)


def design(context, args, directory):
    workspace = Path(context["workspace"])
    from kangti.tools.design.repack import build
    source = inside(workspace, args["source"]) if args.get("source") else Path(context["target"]["structure_path"])
    result = build(source, args["sequence"], directory / "design.pdb", args["seed"])
    result["structure_file"] = str((directory / "design.pdb").relative_to(workspace))
    return result


def predict(context, args, directory):
    root = Path(context["root"])
    from kangti.scoring.measure import predict
    paths, process, ranking = predict(root, context["calculator"], context["reward"]["measurement_protocol"],
        context["target"], {"sequence": args["sequence"]}, directory / "af3")
    return {"artifacts": {k: str(p) for k, p in paths.items()}, "ranking": ranking,
            "elapsed_seconds": process["elapsed_seconds"], "reward_evaluated": False}


def validate_reward_inputs(context, args):
    """Use the measurement validator before reserving an expensive tool call."""
    workspace = Path(context["workspace"])
    candidates = read_json(inside(workspace, args["candidates"]))
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("Candidates must be a nonempty JSON array")
    if len(candidates) > context["toolbox"]["max_candidates_per_call"]:
        raise ValueError("Candidate batch exceeds the configured per-call budget")
    ids, sequences = set(), set()
    for candidate in candidates:
        if not isinstance(candidate, dict):
            raise ValueError("Each candidate must be an object with id, sequence and structure_file")
        candidate_id = safe_id(candidate.get("id"))
        if candidate_id in ids:
            raise ValueError(f"Duplicate candidate ID: {candidate_id}")
        ids.add(candidate_id)
        relative = candidate.get("structure_file")
        if not isinstance(relative, str) or not relative:
            raise ValueError(f"Candidate {candidate_id} needs a workspace-relative structure_file")
        source = inside(workspace, relative)
        if not source.is_file():
            raise ValueError(f"Candidate {candidate_id} structure_file is missing: {relative}")
        from kangti.scoring.measure import validate_design
        validate_design(candidate, context["target"], source)
        if candidate["sequence"] in sequences:
            raise ValueError("Duplicate candidate sequences")
        sequences.add(candidate["sequence"])


def reward(context, args, directory):
    root = Path(context["root"])
    from kangti.scoring.measure import run
    from kangti.scoring.rules import evaluate
    candidates = read_json(inside(context["workspace"], args["candidates"]))
    request = {k: context[k] for k in ("target", "reward", "calculator", "workspace", "toolbox")}
    request.update(candidates=candidates, expected_count=len(candidates))
    write_json(directory / "request.json", request)
    measured = run(root, request, directory / "metrics.json")
    report = evaluate(candidates, measured, context["reward"], len(candidates), target=context["target"])
    write_json(directory / "reward-report.json", report)
    return report


def doctor(context, args, directory):
    root = Path(context["root"])
    workspace = Path(context["workspace"])
    import importlib.metadata
    cfg = context["calculator"]
    if context["toolbox"].get("proteinmpnn"):
        from kangti.tools.design.mpnn import verify_installation
        verify_installation(root, context["toolbox"]["proteinmpnn"])
    for name in context["toolbox"]["readonly_mounts"]:
        if not (root / name).exists():
            raise ValueError(f"Missing shared resource: {name}")
    if importlib.metadata.version("pyrosetta") != cfg["pyrosetta_version"]:
        raise ValueError("Installed PyRosetta differs from the fixed calculator")
    numbering_env = os.environ.copy()
    numbering_env.pop("PYTHONPATH", None)
    numbered = run_process([str(root / context["toolbox"]["numbering_python"]), "-c",
        "import anarcii, torch, sys; assert anarcii.__version__ == sys.argv[1]; assert torch.__version__ == sys.argv[2]; "
        "model=anarcii.Anarcii(cpu=True,ncpu=2,verbose=False); print(anarcii.__version__, torch.__version__)",
        context["toolbox"]["numbering_versions"]["anarcii"], context["toolbox"]["numbering_versions"]["torch"]],
        workspace, directory / "numbering", 120, env=numbering_env)
    if numbered["status"] != "completed":
        raise RuntimeError("ANARCII CPU environment/model check failed; inspect doctor numbering stderr")
    process = run_process([str(root / cfg["af3_python"]), "-c",
        "from alphafold3.common import folding_input; from alphafold3.cpp import cif_dict; "
        "import jax; devices=jax.devices(); assert all(d.platform == 'gpu' for d in devices); print(devices)"],
        workspace, directory / "gpu", 60, env=af3_environment(context))
    if process["status"] != "completed":
        raise RuntimeError("AF3 CUDA check failed; inspect doctor GPU stderr")
    return {"status": "ready", "gpu": (directory / "gpu/stdout.jsonl").read_text().strip(),
            "numbering": (directory / "numbering/stdout.jsonl").read_text().strip(),
            "reward_version": context["reward"]["version"], "tools": catalog()}
