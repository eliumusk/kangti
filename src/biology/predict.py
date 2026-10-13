"""Run the pinned AF3 evaluator and decide which native artifacts count.

Building the request, executing it and selecting the precommitted best sample
live together: a prediction is only evidence once we know which sample produced
it and that the exported files really are that sample.
"""
import csv
import os
from pathlib import Path
import re

from runtime import run_process
from utils import file_hash, inside, verified_file, write_json


def af3_environment(root, cfg):
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.update({key: value.format(root=root) for key, value in cfg["af3_environment"].items()})
    env["JAX_PLATFORMS"] = "cuda"
    return env


def prediction_input(root, protocol, target, candidate):
    """Build a pinned input; a requested target MSA never falls back to none."""
    mode = protocol["msa_mode"]
    if mode not in ("none", "target") or protocol["templates"] != "none":
        raise ValueError("Unsupported MSA/template protocol")
    target_sequence = target["chain_sequences"]["A"]
    msa = ""
    if mode == "target":
        entry = protocol.get("target_msa")
        if not isinstance(entry, dict):
            raise ValueError("Target MSA protocol requires a registered file and checksum")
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
        if len(rows) < 2 or rows[0] != target_sequence:
            raise ValueError("Target MSA query must exactly match the target and include homologs")
        alphabet = set("ACDEFGHIKLMNPQRSTVWYXBZJUO-")
        for row in rows:
            aligned = re.sub("[a-z]", "", row)
            if not row or set(aligned) - alphabet or len(aligned) != len(target_sequence):
                raise ValueError("Target MSA contains invalid residues or aligned row length")
    elif protocol.get("target_msa") is not None:
        raise ValueError("No-MSA protocol cannot silently ignore a registered target MSA")
    data = {"name": "candidate", "dialect": "alphafold3", "version": 3,
            "modelSeeds": protocol["af3_seeds"], "sequences": [
                {"protein": {"id": chain, "sequence": sequence, "unpairedMsa": "", "pairedMsa": "", "templates": []}}
                for chain, sequence in (("A", target_sequence), ("B", candidate["sequence"]))]}
    data["sequences"][0]["protein"]["unpairedMsa"] = msa
    return data


def predict(root, cfg, protocol, target, candidate, directory):
    data = prediction_input(root, protocol, target, candidate)
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "input.json", data)
    script = verified_file(root, cfg["af3_script"])
    weights = verified_file(root, cfg["af3_weights"])
    # A venv interpreter normally symlinks to /usr/bin/python. Preserve its
    # invocation path (and hence venv) while validating the configured directory.
    interpreter = Path(cfg["af3_python"])
    python = inside(root, interpreter.parent) / interpreter.name
    argv = [str(python), str(script),
            "--json_path", str(directory / "input.json"), "--model_dir", str(weights.parent),
            "--output_dir", str(directory / "output"), "--run_data_pipeline=false", "--run_inference=true",
            "--num_recycles", str(protocol["num_recycles"]), "--num_diffusion_samples", str(protocol["num_diffusion_samples"]),
            "--buckets", ",".join(str(x) for x in protocol["buckets"]),
            "--flash_attention_implementation", protocol["flash_attention_implementation"],
            "--compress_large_output_files=false", "--jax_compilation_cache_dir", str(inside(root, cfg["jax_cache"]))]
    env = af3_environment(root, cfg)
    if not env.get("CUDA_VISIBLE_DEVICES"):
        raise ValueError("Live AF3 evaluator requires a leased GPU")
    process = run_process(argv, script.parent, directory / "process", cfg["prediction_timeout_seconds"], env=env)
    if process["status"] != "completed":
        raise RuntimeError(f"AF3 {process['status']}; inspect {directory / 'process'}")
    paths, ranking = selected_artifacts(directory / "output/candidate", protocol)
    return paths, process, ranking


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


def selected_artifacts(base, protocol):
    """Validate the precommitted samples and native maximum-score export."""
    paths = {"structure": base / "candidate_model.cif", "full_data": base / "candidate_confidences.json",
             "summary": base / "candidate_summary_confidences.json"}
    if not all(p.is_file() for p in paths.values()):
        raise ValueError("AF3 did not produce all native selected-sample outputs")
    with (base / "candidate_ranking_scores.csv").open() as stream:
        ranking = list(csv.DictReader(stream))
    expected_samples = {(seed, i) for seed in protocol["af3_seeds"] for i in range(protocol["num_diffusion_samples"])}
    if len(ranking) != len(expected_samples) or {(int(row["seed"]), int(row["sample"])) for row in ranking} != expected_samples:
        raise ValueError("AF3 did not produce the precommitted sample count")
    best = max(ranking, key=lambda row: float(row["ranking_score"]))
    selected = f"seed-{best['seed']}_sample-{best['sample']}"
    # Native summary scores are rounded to 2 decimals. Verify raw selected
    # artifacts against the maximum full-precision CSV row, avoiding roundoff ties.
    for name, suffix in {"structure": "model.cif", "full_data": "confidences.json", "summary": "summary_confidences.json"}.items():
        sample = base / selected / f"candidate_{selected}_{suffix}"
        matches = (same_structure_export(paths[name], sample) if name == "structure"
                   else file_hash(paths[name]) == file_hash(sample))
        if not matches:
            raise ValueError("AF3 selected output is not the highest-ranked requested sample")
    return paths, ranking
