"""Production measurement: validate design, number VHH, predict, compute all gates."""
import csv
import importlib.metadata
import os
from pathlib import Path
import re
import shutil

from utils import digest, file_hash, inside, read_json, safe_id, sequence_changes, verified_file, write_json
from runtime import run_process
from biology.af3 import confidence_metrics, inspect_structure
from biology.numbering import number_sequence
from biology.geometry import calculate as geometry
from biology.ipsae import calculate as ipsae
from biology.structures import cif_to_pdb, pdb_sequences

DEFINITION_REVISION = "germinal-af3-live-pdl1-v1"


def validate_design(candidate, target, source):
    sequence = candidate.get("sequence")
    if not isinstance(sequence, str) or not sequence or set(sequence) - set("ACDEFGHIKLMNPQRSTVWY"):
        raise ValueError("Expected a canonical VHH amino-acid sequence")
    if pdb_sequences(source) != {"A": target["chain_sequences"]["A"], "B": sequence}:
        raise ValueError("Design coordinates do not match candidate and target sequences")
    original = target.get("seed_binder_sequence", "")
    return ([f"{a}{i}{b}" for i, a, b in sequence_changes(original, sequence)]
            if len(original) == len(sequence) else ["different_length_from_reference"])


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


def measure_candidate(root, request, target, protocol, candidate, directory):
    cfg, reward = request["calculator"], request["reward"]
    source = inside(request["workspace"], candidate["structure_file"])
    design = directory / "design.pdb"
    shutil.copyfile(source, design)
    changes = validate_design(candidate, target, design)
    annotation = number_sequence(root, request["toolbox"], candidate["sequence"], directory)
    geometry_target = target | {key: annotation[key] for key in ("cdr_positions", "cdr3_positions")}
    paths, process, ranking = predict(root, cfg, protocol, target, candidate, directory / "af3")
    full = read_json(paths["full_data"])
    values, missing = confidence_metrics(full, read_json(paths["summary"]))
    if missing:
        raise ValueError("Fresh AF3 result lacks required native confidence values")
    info = inspect_structure(paths["structure"], full)
    if info["protein_sequences"] != {"A": target["chain_sequences"]["A"], "B": candidate["sequence"]}:
        raise ValueError("AF3 output chains/sequences do not match the submitted task")
    pair, pair_details = ipsae(root, cfg["ipsae"], paths, directory / "ipsae", "A", "B")
    values.update(pair)
    predicted_pdb = directory / "prediction.pdb"
    cif_to_pdb(paths["structure"], predicted_pdb)
    structural, structural_details = geometry(root, design, predicted_pdb, geometry_target, protocol, directory / "geometry")
    values.update(structural)
    if set(values) != {rule["name"] for rule in reward["rules"]}:
        raise ValueError("Live evaluation did not compute precisely all configured gates")
    return {"id": candidate["id"], "metrics": values,
        "metric_models": {name: "AF3" for name in pair | {k: values[k] for k in values if k.startswith("external_")}},
        "artifact_provenance": {"mutations": changes, "design_sha256": file_hash(design),
            "af3_files": {name: {"path": str(path), "sha256": file_hash(path)} for name, path in paths.items()},
            "ranking": ranking, "prediction_elapsed_seconds": process["elapsed_seconds"],
            "ipsae": pair_details, "geometry": structural_details}}


def run(root, request, output):
    import pyrosetta as pr
    root, output = Path(root).resolve(), Path(output).resolve()
    cfg, reward, target = request["calculator"], request["reward"], request["target"]
    protocol = reward["measurement_protocol"]
    if cfg["definition_revision"] != DEFINITION_REVISION or reward["required_provenance"]["definition_revision"] != DEFINITION_REVISION:
        raise ValueError("Live calculator definition revision mismatch")
    if protocol["predictor"] != "AF3" or protocol["sample_selection"] != "best" or protocol["relax_mode"] != "single" or protocol["msa_mode"] not in ("none", "target") or protocol["templates"] != "none":
        raise ValueError("Unsupported live pilot prediction protocol")
    if (protocol["ipsae_pae_cutoff"], protocol["ipsae_distance_cutoff"]) != (cfg["ipsae"]["pae_cutoff"], cfg["ipsae"]["distance_cutoff"]):
        raise ValueError("ipSAE configuration and Reward protocol disagree")
    if importlib.metadata.version("pyrosetta") != cfg["pyrosetta_version"]:
        raise ValueError("PyRosetta environment differs from the pinned version")
    pr.init(f"-mute all -constant_seed -jran {protocol['rosetta_seed']}")
    observations = []
    for candidate in request["candidates"]:
        directory = output.parent / "candidates" / safe_id(candidate["id"])
        directory.mkdir(parents=True, exist_ok=False)
        try:
            observations.append(measure_candidate(root, request, target, protocol, candidate, directory))
        except Exception as exc:
            # 单个候选失败（如 AF3 输出含 0,0,0 退化原子导致 PyRosetta 崩溃）
            # 不拖死整批：记录错误、metrics 留空，evaluate 判为 incomplete。
            observations.append({"id": candidate["id"], "metrics": {},
                                 "error": f"{type(exc).__name__}: {exc}"})
    result = {"reward_version": reward["version"], "provenance": {
        "evaluator": "germinal-af3-live", "version": "1.0.0", "definition_revision": DEFINITION_REVISION,
        "candidate_sha256": digest(request["candidates"]), "target_sha256": digest(target),
        "reward_sha256": digest(reward), "protocol_sha256": digest(protocol), "calculator_sha256": digest(cfg),
        "prediction_executed": True, "af3_commit": cfg["af3_commit"], "af3_weights_sha256": cfg["af3_weights"]["sha256"],
        "pyrosetta_version": importlib.metadata.version("pyrosetta")}, "candidates": observations}
    write_json(output, result)
    return result
