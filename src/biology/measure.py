"""The reward measurement chain: validate a candidate, predict it, measure every gate.

Measurement is a resumable queue, not one transaction. A candidate costs a fresh
AF3 prediction (about two minutes), so a batch of sixty runs far past one tool
call's budget. `metrics.json` is therefore rewritten after every candidate, and a
later call with the same candidate list skips what is already recorded and
continues. A candidate that raised is kept as an error and never retried, so
every call makes progress and no finished prediction is ever thrown away.
"""
import importlib.metadata
from pathlib import Path
import shutil
import time

from utils import digest, file_hash, inside, read_json, safe_id, sequence_changes, write_json
from biology.af3 import confidence_metrics, inspect_structure
from biology.geometry import calculate as geometry
from biology.ipsae import calculate as ipsae
from biology.numbering import number_sequence
from biology.predict import predict
from biology.structures import cif_to_pdb, pdb_sequences

DEFINITION_REVISION = "germinal-af3-live-pdl1-v1"
RESUME_KEYS = ("candidate_sha256", "target_sha256", "reward_sha256", "protocol_sha256", "calculator_sha256")


def validate_design(candidate, target, source):
    sequence = candidate.get("sequence")
    if not isinstance(sequence, str) or not sequence or set(sequence) - set("ACDEFGHIKLMNPQRSTVWY"):
        raise ValueError("Expected a canonical VHH amino-acid sequence")
    if pdb_sequences(source) != {"A": target["chain_sequences"]["A"], "B": sequence}:
        raise ValueError("Design coordinates do not match candidate and target sequences")
    original = target.get("seed_binder_sequence", "")
    return ([f"{a}{i}{b}" for i, a, b in sequence_changes(original, sequence)]
            if len(original) == len(sequence) else ["different_length_from_reference"])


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


def provenance(request):
    cfg, reward = request["calculator"], request["reward"]
    return {"evaluator": "germinal-af3-live", "version": "1.0.0", "definition_revision": DEFINITION_REVISION,
        "candidate_sha256": digest(request["candidates"]), "target_sha256": digest(request["target"]),
        "reward_sha256": digest(reward), "protocol_sha256": digest(reward["measurement_protocol"]),
        "calculator_sha256": digest(cfg), "prediction_executed": True,
        "af3_commit": cfg["af3_commit"], "af3_weights_sha256": cfg["af3_weights"]["sha256"],
        "pyrosetta_version": importlib.metadata.version("pyrosetta")}


def measurement(request, observations, pending):
    return {"reward_version": request["reward"]["version"], "provenance": provenance(request),
            "candidates": observations, "pending_candidates": list(pending)}


def resume_state(output, request):
    """Observations already recorded for this exact candidate panel, target and reward.

    A mismatch means one output directory is being reused for different work, which
    would mix two evaluations; that is an error, never a silent full redo.
    """
    if not output.is_file():
        return []
    recorded, expected = read_json(output), provenance(request)
    same = recorded.get("reward_version") == request["reward"]["version"] and not any(
        recorded.get("provenance", {}).get(key) != expected[key] for key in RESUME_KEYS)
    if not same:
        raise ValueError(f"{output} already records a different evaluation; use a new --output directory")
    return list(recorded.get("candidates", []))


def check_configuration(cfg, reward, protocol):
    if cfg["definition_revision"] != DEFINITION_REVISION or reward["required_provenance"]["definition_revision"] != DEFINITION_REVISION:
        raise ValueError("Live calculator definition revision mismatch")
    if protocol["predictor"] != "AF3" or protocol["sample_selection"] != "best" or protocol["relax_mode"] != "single" or protocol["msa_mode"] not in ("none", "target") or protocol["templates"] != "none":
        raise ValueError("Unsupported live pilot prediction protocol")
    if (protocol["ipsae_pae_cutoff"], protocol["ipsae_distance_cutoff"]) != (cfg["ipsae"]["pae_cutoff"], cfg["ipsae"]["distance_cutoff"]):
        raise ValueError("ipSAE configuration and Reward protocol disagree")
    if importlib.metadata.version("pyrosetta") != cfg["pyrosetta_version"]:
        raise ValueError("PyRosetta environment differs from the pinned version")


def run(root, request, output, budget_seconds=None):
    import pyrosetta as pr
    root, output = Path(root).resolve(), Path(output).resolve()
    cfg, reward, target = request["calculator"], request["reward"], request["target"]
    protocol = reward["measurement_protocol"]
    check_configuration(cfg, reward, protocol)
    pr.init(f"-mute all -constant_seed -jran {protocol['rosetta_seed']}")
    observations = resume_state(output, request)
    queue = [c for c in request["candidates"] if c["id"] not in {o["id"] for o in observations}]
    state = measurement(request, observations, [c["id"] for c in queue])
    write_json(output, state)
    deadline = None if budget_seconds is None else time.monotonic() + budget_seconds
    started, measured_here = time.monotonic(), 0
    while queue:
        now = time.monotonic()
        # 预算里至少留出"一个候选"的平均耗时，正在跑的候选才不会被硬超时打断。
        if measured_here and deadline is not None and now + (now - started) / measured_here > deadline:
            break
        candidate = queue.pop(0)
        directory = output.parent / "candidates" / safe_id(candidate["id"])
        if directory.exists():
            # 只有硬超时才会留下没有记录的空壳目录：那是草稿不是证据，重跑。
            shutil.rmtree(directory)
        directory.mkdir(parents=True)
        try:
            observations.append(measure_candidate(root, request, target, protocol, candidate, directory))
        except Exception as exc:
            # 单个候选失败（如 AF3 输出含 0,0,0 退化原子导致 PyRosetta 崩溃）
            # 不拖死整批：记录错误、metrics 留空，evaluate 判为 incomplete。
            observations.append({"id": candidate["id"], "metrics": {},
                                 "error": f"{type(exc).__name__}: {exc}"})
        measured_here += 1
        state = measurement(request, observations, [c["id"] for c in queue])
        write_json(output, state)
    return state
