"""Built-in scientific tool adapters. No campaign or agent decisions."""
import os
from pathlib import Path
from kernel.utils import inside, read_json, safe_id, write_json
from kernel.process import run_process

def af3_environment(context):
    from biology.predict import af3_environment as build
    return build(context["root"], context["calculator"])

def sample(context, args, directory):
    from biology.mpnn import sample
    return sample(context, args, directory)


def inspect(context, args, directory):
    workspace = Path(context["workspace"])
    from biology.structures import pdb_sequences
    return {"chain_sequences": pdb_sequences(inside(workspace, args["structure"]))}


def number(context, args, directory):
    root = Path(context["root"])
    from biology.numbering import number_sequence
    return number_sequence(root, context["toolbox"], args["sequence"], directory)


def design(context, args, directory):
    """Build one or many VHH structures on a backbone with the pinned repacker.

    Single mode (`--sequence`) keeps the historical result shape. Batch mode
    (`--input`, a JSON array of {sequence, seed?, source?}) runs the same build
    per item and returns `{"designs": [...]}` so one call can prepare a whole
    batch. No item is ever silently skipped: the first invalid item fails the
    call, exactly as N separate single calls would.
    """
    workspace = Path(context["workspace"])
    from biology.repack import build
    if args.get("input") is not None and args.get("sequence") is not None:
        raise ValueError("design accepts exactly one of --sequence or --input")
    if args.get("input") is not None:
        items = read_json(inside(workspace, args["input"]))
        if not isinstance(items, list) or not items:
            raise ValueError("design --input must be a nonempty JSON array")
        designs = []
        for index, item in enumerate(items, 1):
            if not isinstance(item, dict):
                raise ValueError(f"design item {index} must be an object")
            sequence = item.get("sequence")
            if not isinstance(sequence, str) or not sequence:
                raise ValueError(f"design item {index} needs a sequence")
            seed = item.get("seed", args["seed"])
            if type(seed) is not int:
                raise ValueError(f"design item {index} seed must be an integer")
            source_name = item.get("source", args.get("source"))
            source = inside(workspace, source_name) if source_name else Path(context["target"]["structure_path"])
            output = directory / f"design-{index:03d}.pdb"
            result = build(source, sequence, output, seed)
            designs.append({
                "sequence": sequence,
                "seed": seed,
                "structure_file": str(output.relative_to(workspace)),
                "mutation_count": len(result.get("mutations") or ()),
                "local_rosetta_energy": result.get("local_rosetta_energy"),
            })
        return {"designs": designs, "count": len(designs)}
    if args.get("sequence") is None:
        raise ValueError("design requires exactly one of --sequence or --input")
    source = inside(workspace, args["source"]) if args.get("source") else Path(context["target"]["structure_path"])
    result = build(source, args["sequence"], directory / "design.pdb", args["seed"])
    result["structure_file"] = str((directory / "design.pdb").relative_to(workspace))
    return result


def perturb(context, args, directory):
    """Rigid-body pose variants of a parent complex; sequences are untouched."""
    workspace = Path(context["workspace"])
    from biology.perturb import perturb
    source = inside(workspace, args["source"])
    result = perturb(source, directory, count=args["count"], mode=args["mode"],
                     angle_max=args["angle_max"])
    for variant in result["variants"]:
        variant["structure_file"] = str(
            (directory / Path(variant["structure_file"]).name).relative_to(workspace))
    result["source"] = str(source.relative_to(workspace))
    return result


def _confidence(paths):
    from biology.af3 import confidence_metrics
    metrics, missing = confidence_metrics(read_json(paths["full_data"]), read_json(paths["summary"]))
    if missing:
        raise ValueError("Fresh AF3 result lacks required native confidence values")
    return metrics


def predict(context, args, directory):
    root = Path(context["root"])
    protocol = context["reward"]["measurement_protocol"]
    sequences = args["sequence"]
    if isinstance(sequences, str):
        from biology.predict import predict as predict_single
        paths, process, ranking = predict_single(
            root, context["calculator"], protocol, context["target"],
            {"sequence": sequences}, directory / "af3", execution=context.get("execution"))
        return {"sequence": sequences, "artifacts": {k: str(p) for k, p in paths.items()},
                "metrics": _confidence(paths), "ranking": ranking,
                "elapsed_seconds": process["elapsed_seconds"], "reward_evaluated": False}
    if not isinstance(sequences, list) or not sequences:
        raise ValueError("predict sequence must be a string or a non-empty list")
    for sequence in sequences:
        if not isinstance(sequence, str) or not sequence.strip():
            raise ValueError("predict sequences must be non-empty strings")
    from biology.predict import predict_batch
    jobs = [(f"predict-{index:03d}", {"sequence": sequence})
            for index, sequence in enumerate(sequences, 1)]
    results, process = predict_batch(root, context["calculator"], protocol, context["target"],
                                     jobs, directory / "af3", execution=context.get("execution"))
    workspace = Path(context["workspace"])
    predictions = []
    for name, candidate in jobs:
        prediction = results[name]
        predictions.append({
            "sequence": candidate["sequence"],
            "artifacts": {key: str(Path(path).relative_to(workspace))
                          for key, path in prediction["paths"].items()},
            "metrics": _confidence(prediction["paths"]),
            "ranking": prediction["ranking"],
        })
    return {"predictions": predictions, "elapsed_seconds": process["elapsed_seconds"],
            "reward_evaluated": False}


def validate_reward_inputs(context, args):
    """Use the measurement validator before reserving an expensive tool call."""
    workspace = Path(context["workspace"])
    candidates = read_json(inside(workspace, args["candidates"]))
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("Candidates must be a nonempty JSON array")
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
        from biology.measure import validate_design
        validate_design(candidate, context["target"], source)
        if candidate["sequence"] in sequences:
            raise ValueError("Duplicate candidate sequences")
        sequences.add(candidate["sequence"])


def reward(context, args, directory):
    root = Path(context["root"])
    from biology.measure import run
    from biology.rules import evaluate
    candidates = read_json(inside(context["workspace"], args["candidates"]))
    request = {k: context[k] for k in ("target", "reward", "calculator", "workspace", "toolbox")}
    request.update(candidates=candidates, expected_count=len(candidates),
                   execution=context.get("execution", {}))
    write_json(directory / "request.json", request)
    measured = run(root, request, directory / "metrics.json", budget_seconds=args.get("budget_seconds"))
    report = evaluate(candidates, measured, context["reward"], len(candidates), target=context["target"])
    observations = {row['id']: row for row in measured['candidates']}
    for row in report['candidates']:
        observation = observations.get(row['id'], {})
        origin = observation.get('artifact_provenance', {})
        if origin.get('prediction_id'):
            row['prediction'] = {
                'id': origin['prediction_id'], 'cache_key': origin['prediction_cache_key'],
                'input_type': 'sequence_only', 'reused': origin['prediction_reused'],
                'reused_from': origin['prediction_reused_from'],
                'structure_file': str(directory / 'candidates' / row['id'] / 'prediction.pdb'),
                'metrics': {k: v for k, v in observation['metrics'].items() if k != 'sc_rmsd'},
                'artifact_provenance': origin}
    # 一次调用只跑得完预算内的候选；未跑完的列出来，用同一份候选文件再调一次即可续跑。
    report["pending_candidates"] = measured["pending_candidates"]
    report["measurement_complete"] = not measured["pending_candidates"]
    write_json(directory / "reward-report.json", report)
    return report


def doctor(context, args, directory):
    root = Path(context["root"])
    workspace = Path(context["workspace"])
    import importlib.metadata
    cfg = context["calculator"]
    if context["toolbox"].get("proteinmpnn"):
        from biology.mpnn import verify_installation
        verify_installation(root, context["toolbox"]["proteinmpnn"])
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
            "scope": "v4_evaluator", "checked_components": ["af3_cuda", "numbering", "proteinmpnn", "pyrosetta"],
            "numbering": (directory / "numbering/stdout.jsonl").read_text().strip(),
            "reward_version": context["reward"]["version"]}
