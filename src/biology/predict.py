"""Run the pinned AF3 evaluator and decide which native artifacts count.

Building the request, executing it and selecting the precommitted best sample
live together: a prediction is only evidence once we know which sample produced
it and that the exported files really are that sample.
"""
import csv
import os
from pathlib import Path
import re

from kernel.utils import file_hash, repo_path, verified_file, write_json

# The job name used when a single candidate runs on its own (the standalone `predict`
# tool). A batch names every job after its candidate id instead.
AF3_JOB = "candidate"


def af3_environment(root, cfg):
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.update({key: value.format(root=root) for key, value in cfg["af3_environment"].items()})
    env["JAX_PLATFORMS"] = "cuda"
    return env


def _validated_a3m(root, entry, sequence, label):
    """Read and validate a registered A3M: query row must equal the chain sequence."""
    msa = verified_file(root, entry).read_text()
    rows = []
    for line in msa.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            rows.append("")
        elif rows:
            rows[-1] += line
        else:
            raise ValueError("Target MSA must be A3M with FASTA headers")
    if len(rows) < 2 or rows[0] != sequence:
        raise ValueError(f"{label} MSA query must exactly match the sequence and include homologs")
    alphabet = set("ACDEFGHIKLMNPQRSTVWYXBZJUO-")
    for row in rows:
        aligned = re.sub("[a-z]", "", row)
        if not row or set(aligned) - alphabet or len(aligned) != len(sequence):
            raise ValueError(f"{label} MSA contains invalid residues or aligned row length")
    return msa


def prediction_input(root, protocol, target, candidate, name=AF3_JOB):
    """Build a pinned input; a requested target MSA never falls back to none.

    V4 adds the ``target_binder`` mode: the binder chain also gets its own
    registered UniRef MSA. Calibration (2026-10-25, rounds 2-4) showed this
    recovers real immune-derived binder interfaces (2/33 -> 16/33 at
    ipTM>=0.75) while same-epitope scaffold decoys still fail Stage-I in
    both modes (12/12); designed candidates keep the ``target`` mode to
    hold the Adaptyv-measured specificity.
    """
    mode = protocol["msa_mode"]
    if mode not in ("none", "target", "target_binder") or protocol["templates"] != "none":
        raise ValueError("Unsupported MSA/template protocol")
    target_sequence = target["chain_sequences"]["A"]
    msa = ""
    if mode in ("target", "target_binder"):
        entry = protocol.get("target_msa")
        if not isinstance(entry, dict):
            raise ValueError("Target MSA protocol requires a registered file and checksum")
        msa = _validated_a3m(root, entry, target_sequence, "Target")
    binder_msa = ""
    if mode == "target_binder":
        entry = protocol.get("binder_msa")
        if not isinstance(entry, dict):
            raise ValueError("target_binder protocol requires a registered binder MSA")
        binder_msa = _validated_a3m(root, entry, candidate["sequence"], "Binder")
    elif protocol.get("binder_msa") is not None and mode == "target":
        raise ValueError("target protocol cannot silently ignore a registered binder MSA")
    elif protocol.get("target_msa") is not None and mode == "none":
        raise ValueError("No-MSA protocol cannot silently ignore a registered target MSA")
    data = {"name": name, "dialect": "alphafold3", "version": 3,
            "modelSeeds": protocol["af3_seeds"], "sequences": [
                {"protein": {"id": chain, "sequence": sequence, "unpairedMsa": "", "pairedMsa": "", "templates": []}}
                for chain, sequence in (("A", target_sequence), ("B", candidate["sequence"]))]}
    data["sequences"][0]["protein"]["unpairedMsa"] = msa
    if binder_msa:
        data["sequences"][1]["protein"]["unpairedMsa"] = binder_msa
    return data


def predict(root, cfg, protocol, target, candidate, directory, cancel=None, execution=None):
    """One candidate through the pinned AF3 evaluator (the standalone `predict` tool)."""
    results, process = predict_batch(root, cfg, protocol, target, [(AF3_JOB, candidate)], directory,
                                     cancel=cancel, execution=execution)
    return results[AF3_JOB]["paths"], process, results[AF3_JOB]["ranking"]


def predict_batch(root, cfg, protocol, target, jobs, directory, cancel=None, execution=None):
    """Run one pinned AF3 process for several candidates, through `--input_dir`.

    AF3 builds the model and loads the weights once and then folds every job in the
    directory, so a batch pays that per-process startup a single time instead of once per
    candidate. Each job's artifacts land in `<directory>/output/<name>/`, named after its
    `name`; `jobs` must use unique names that are already filename-safe.
    """
    from kernel.process import gpu_process

    names = [name for name, _ in jobs]
    if len(set(names)) != len(names):
        raise ValueError("AF3 batch job names must be unique")
    inputs = directory / "inputs"
    inputs.mkdir(parents=True, exist_ok=False)
    for name, candidate in jobs:
        write_json(inputs / f"{name}.json", prediction_input(root, protocol, target, candidate, name))
    script = verified_file(root, cfg["af3_script"])
    weights = verified_file(root, cfg["af3_weights"])
    # A venv interpreter normally symlinks to /usr/bin/python. Preserve its
    # invocation path (and hence venv) while accepting worktree-shared assets.
    python = repo_path(root, cfg["af3_python"])
    argv = [str(python), str(script),
            "--input_dir", str(inputs), "--model_dir", str(weights.parent),
            "--output_dir", str(directory / "output"), "--run_data_pipeline=false", "--run_inference=true",
            "--num_recycles", str(protocol["num_recycles"]), "--num_diffusion_samples", str(protocol["num_diffusion_samples"]),
            "--buckets", ",".join(str(x) for x in protocol["buckets"]),
            "--flash_attention_implementation", protocol["flash_attention_implementation"],
            "--compress_large_output_files=false", "--jax_compilation_cache_dir", str(repo_path(root, cfg["jax_cache"]))]
    env = af3_environment(root, cfg)
    execution = execution or {}
    process = gpu_process(root, argv, script.parent, directory / "process",
                          cfg["prediction_timeout_seconds"],
                          lambda uuid: env | {"CUDA_VISIBLE_DEVICES": uuid or ""},
                          gpus=execution.get("gpu_ids"), minimum_free_mb=execution.get("minimum_free_mb"),
                          host=execution.get("host"), queue_timeout=execution.get("queue_timeout"),
                          cancel=cancel)
    if process["status"] != "completed":
        raise RuntimeError(f"AF3 {process['status']}; inspect {directory / 'process'}")
    results = {}
    for name, _ in jobs:
        paths, ranking = selected_artifacts(directory / "output" / name, protocol, name)
        results[name] = {"paths": paths, "ranking": ranking}
    return results, process


def same_structure_export(first, second):
    """Ignore only AF3's volatile model-group export time, never structure data."""
    if file_hash(first) == file_hash(second):
        return True
    timestamp = re.compile(
        r'(?m)^(_ma_model_list\.model_group_name[ \t]+"AlphaFold[^"\r\n]* @ )'
        r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(\)"[ \t]*)$')
    left, nleft = timestamp.subn(r'\1<export-time>\2', first.read_text())
    right, nright = timestamp.subn(r'\1<export-time>\2', second.read_text())
    return nleft == nright == 1 and left == right


def selected_artifacts(base, protocol, name=AF3_JOB):
    """Validate the precommitted samples and native maximum-score export."""
    paths = {"structure": base / f"{name}_model.cif", "full_data": base / f"{name}_confidences.json",
             "summary": base / f"{name}_summary_confidences.json"}
    if not all(p.is_file() for p in paths.values()):
        raise ValueError("AF3 did not produce all native selected-sample outputs")
    with (base / f"{name}_ranking_scores.csv").open() as stream:
        ranking = list(csv.DictReader(stream))
    expected_samples = {(seed, i) for seed in protocol["af3_seeds"] for i in range(protocol["num_diffusion_samples"])}
    if len(ranking) != len(expected_samples) or {(int(row["seed"]), int(row["sample"])) for row in ranking} != expected_samples:
        raise ValueError("AF3 did not produce the precommitted sample count")
    best = max(ranking, key=lambda row: float(row["ranking_score"]))
    selected = f"seed-{best['seed']}_sample-{best['sample']}"
    # Native summary scores are rounded to 2 decimals. Verify raw selected
    # artifacts against the maximum full-precision CSV row, avoiding roundoff ties.
    for kind, suffix in {"structure": "model.cif", "full_data": "confidences.json", "summary": "summary_confidences.json"}.items():
        sample = base / selected / f"{name}_{selected}_{suffix}"
        matches = (same_structure_export(paths[kind], sample) if kind == "structure"
                   else file_hash(paths[kind]) == file_hash(sample))
        if not matches:
            raise ValueError("AF3 selected output is not the highest-ranked requested sample")
    return paths, ranking
