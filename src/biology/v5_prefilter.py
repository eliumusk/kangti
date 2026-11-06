"""Fast, advisory-only AF3 diagnostics; never a substitute for the V5 verdict."""
import argparse
import time
from pathlib import Path

from biology.af3 import confidence_metrics, inspect_structure
from biology.ipsae import calculate as calculate_ipsae
from utils import digest, file_hash, now, read_json, safe_id, write_json

SCREEN_VERSION = "v5-fast-screen-advisory-20261104"
METRIC_NAMES = ("ipsae", "pdockq2", "external_iptm", "external_ptm", "external_pae", "external_plddt")


def screen_seed(request):
    seeds = request["jobs"][0]["protocol"]["af3_seeds"]
    if len(seeds) != request["reward"]["ensemble"]["seeds_per_model"] or len(set(seeds)) != len(seeds):
        raise ValueError("V5 fast screen requires the complete precommitted AF3 seed list")
    if any(job["protocol"]["af3_seeds"] != seeds for job in request["jobs"]):
        raise ValueError("All candidates must share the precommitted AF3 seed list")
    return seeds[0]


def _validated_prediction(path, request, seed):
    prediction = read_json(path)
    if prediction.get("status") != "completed" or prediction.get("model") != "alphafold3" or prediction.get("seed") != seed:
        raise ValueError("AF3 fast-screen prediction provenance mismatch")
    rows = prediction["representatives"]
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("AF3 prediction contains duplicate candidate IDs")
    expected = request | {"model": "alphafold3", "seed": seed}
    for row in rows:
        structure = Path(row["paths"]["structure"]).resolve()
        attempt = next((parent for parent in structure.parents
                        if parent.parent == path.parent and parent.name.startswith("attempt-")), None)
        if attempt is None or not (attempt / "request.json").is_file():
            raise ValueError("AF3 prediction lacks its exact request record")
        if read_json(attempt / "request.json") != expected:
            raise ValueError("AF3 prediction was produced under a different target or protocol")
    return prediction


def _validate_representative(row, job, seed):
    if row.get("id") != job["id"] or row.get("model") != "alphafold3" or row.get("seed") != seed:
        raise ValueError(f"AF3 representative identity mismatch for {job['id']}")
    paths = {name: Path(value) for name, value in row["paths"].items()}
    if set(paths) != {"structure", "full_data", "summary"} or not all(path.is_file() for path in paths.values()):
        raise ValueError(f"AF3 representative files are incomplete for {job['id']}")
    for name, expected in row.get("path_sha256", {}).items():
        if name in paths and file_hash(paths[name]) != expected:
            raise ValueError(f"AF3 representative checksum mismatch for {job['id']}: {name}")
    full = read_json(paths["full_data"])
    info = inspect_structure(paths["structure"], full)
    expected = {"A": job["target"]["chain_sequences"]["A"], "B": job["sequence"]}
    if info["protein_sequences"] != expected:
        raise ValueError(f"AF3 representative sequence mismatch for {job['id']}")
    return paths, full


def measure_candidate(root, request, job, row, seed, calculator, directory):
    directory = Path(directory)
    final = directory / "result.json"
    request_sha256 = digest(request)
    if final.is_file():
        existing = read_json(final)
        if existing.get("id") != job["id"] or existing.get("request_sha256") != request_sha256:
            raise ValueError(f"Existing fast-screen result belongs to another request: {final}")
        return existing
    started = time.perf_counter()
    paths, full = _validate_representative(row, job, seed)
    values, missing = confidence_metrics(full, read_json(paths["summary"]))
    if missing:
        raise ValueError(f"Missing native AF3 confidence values: {missing}")
    attempt = directory / f"attempt-{len(list(directory.glob('attempt-*'))) + 1:02d}"
    pair, pair_details = calculate_ipsae(root, calculator["ipsae"], paths, attempt / "ipsae", "A", "B")
    values.update(pair)
    if set(values) != set(METRIC_NAMES):
        raise ValueError("Fast-screen metric contract mismatch")
    result = {
        "id": job["id"], "status": "completed", "decision": "advisory",
        "full_v5_evaluated": False, "model": "alphafold3", "seed": seed,
        "metrics": values, "metric_rounding_decimals": job["protocol"].get("metric_rounding_decimals"),
        "request_sha256": request_sha256, "paths": row["paths"], "path_sha256": row["path_sha256"],
        "ranking": row["ranking"], "ipSAE": pair_details,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
    }
    write_json(final, result)
    return result


def screen(request_path, output, reuse_from=None, config=None):
    from settings import load_config
    from biology.v5_panel import predict_shard

    request_path = Path(request_path).resolve()
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    request = read_json(request_path)
    jobs = request["jobs"]
    if not jobs or len({job["id"] for job in jobs}) != len(jobs):
        raise ValueError("Fast screen requires nonempty jobs with unique IDs")
    if request["reward"].get("config_name") != "reward_v5":
        raise ValueError("Fast screen requires the V5 request contract")
    seed = screen_seed(request)
    recorded = output / "request.json"
    if recorded.is_file() and read_json(recorded) != request:
        raise ValueError("This output directory already belongs to a different fast-screen request")
    write_json(recorded, request)
    started_at, started = now(), time.perf_counter()
    config = load_config() if config is None else config
    calculator = config["calculator"]
    source = Path(reuse_from).resolve() if reuse_from else output
    prediction_result = source / "predictions/alphafold3" / f"seed-{seed}/result.json"
    errors = []
    if not prediction_result.is_file():
        if reuse_from:
            raise ValueError(f"Replay is missing its AF3 result: {prediction_result}")
        try:
            prediction_result = predict_shard(Path(request["root"]), request_path, output, "alphafold3", seed, config)
        except Exception as exc:
            errors.append({"model": "alphafold3", "seed": seed, "error": str(exc)})
    representatives = {}
    model_version, parameters, prediction_sha256 = None, None, None
    if prediction_result.is_file():
        prediction = _validated_prediction(prediction_result, request, seed)
        representatives = {row["id"]: row for row in prediction["representatives"]}
        model_version = prediction.get("model_version")
        parameters = prediction.get("parameters")
        prediction_sha256 = file_hash(prediction_result)
    rows = []
    for job in jobs:
        row = representatives.get(job["id"])
        if row is None:
            rows.append({"id": job["id"], "status": "incomplete", "decision": "advisory",
                         "full_v5_evaluated": False, "model": "alphafold3", "seed": seed,
                         "error": "AF3 representative unavailable"})
            continue
        try:
            rows.append(measure_candidate(Path(request["root"]), request, job, row, seed,
                                          calculator, output / "fast_screen" / safe_id(job["id"])))
        except Exception as exc:
            errors.append({"id": job["id"], "error": str(exc)})
            rows.append({"id": job["id"], "status": "incomplete", "decision": "advisory",
                         "full_v5_evaluated": False, "model": "alphafold3", "seed": seed,
                         "error": str(exc)})
    result = {
        "screen_version": SCREEN_VERSION, "stage": "v5_fast_screen", "mode": "advisory_uncalibrated",
        "status": "incomplete" if any(row["status"] != "completed" for row in rows) else "completed",
        "candidate_count": len(rows), "model": "alphafold3", "seed": seed,
        "reward_version": request["reward"]["version"], "reward_sha256": digest(request["reward"]),
        "request_sha256": digest(request), "prediction_result_sha256": prediction_sha256,
        "prediction_provenance": {"model_version": model_version, "parameters": parameters},
        "reused_prediction_from": str(source) if reuse_from else None,
        "errors": errors, "started_at": started_at, "finished_at": now(),
        "elapsed_seconds": round(time.perf_counter() - started, 3), "candidates": rows,
    }
    write_json(output / "fast_screen/summary.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True, help="Prepared V5 request")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reuse-from", type=Path, help="Existing V5 output containing the same AF3 seed")
    args = parser.parse_args(argv)
    result = screen(args.request, args.output, args.reuse_from)
    return 1 if result["status"] != "completed" else 0


if __name__ == "__main__":
    raise SystemExit(main())
