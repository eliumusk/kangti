"""Run the experimental V5 ensemble on a precommitted existing candidate panel."""
import argparse
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, ThreadPoolExecutor, as_completed, wait
import csv
import json
import os
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from runtime import cache_environment, gpu_lease, install_cancellation, restore_handlers, run_process
from settings import load_config
from utils import digest, file_hash, inside, now, read_json, safe_id, write_json
from biology.numbering import number_sequence
from biology.v5_predict import MODEL_PACKAGES, MODEL_PYTHON
from biology.v5_reward import check_configuration, evaluate_candidate, summarize


def prepare(source_request, output, candidates_path=None):
    source = read_json(source_request)
    target = source["target"]
    protocol = source["reward"]["measurement_protocol"] | {
        "af3_seeds": [20260929 + i for i in range(5)],
        "num_diffusion_samples": 2, "templates": "none", "sample_selection": "native_best_within_seed",
    }
    candidates = read_json(candidates_path) if candidates_path else source["candidates"]
    if not candidates or len({candidate["id"] for candidate in candidates}) != len(candidates):
        raise ValueError("V5 candidates must be nonempty and have unique IDs")
    if len({candidate["sequence"] for candidate in candidates}) != len(candidates):
        raise ValueError("V5 panel cannot inflate its pass rate with duplicate sequences")
    workspace = Path(source["workspace"])
    from biology.measure import validate_design
    jobs = []
    for candidate in candidates:
        source_pdb = inside(workspace, candidate["structure_file"])
        mutations = validate_design(candidate, target, source_pdb)
        design = output / "inputs" / "designs" / f"{safe_id(candidate['id'])}.pdb"
        design.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_pdb, design)
        annotation = number_sequence(ROOT, source["toolbox"], candidate["sequence"], output / "inputs" / "numbering" / safe_id(candidate["id"]))
        geometry_target = target | {key: annotation[key] for key in ("cdr_positions", "cdr3_positions")}
        jobs.append({"id": candidate["id"], "sequence": candidate["sequence"], "design": str(design),
                     "target": geometry_target, "protocol": protocol, "mutations": mutations,
                     "source_structure": str(source_pdb), "source_structure_sha256": file_hash(source_pdb)})
    reward = read_json(ROOT / "src/biology/reward_v5.json")
    reward["version"] = (source["reward"]["version"]
                         if source["reward"].get("config_name") == "reward_v5"
                         else "zcx-v5-isg15-pdl1-shadow-20261103")
    reward["measurement_protocol"] = protocol
    check_configuration(reward)
    request = {"root": str(ROOT), "jobs": jobs, "reward": reward,
               "source_request": str(source_request), "source_request_sha256": file_hash(source_request)}
    write_json(output / "request.json", request)
    return request


def _environment(root, model):
    env = {key: value for key, value in os.environ.items()
           if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CUDA_VISIBLE_DEVICES")}
    env.update({"PYTHONPATH": str(ROOT / "src"), "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "4",
                "HF_HOME": str(ROOT / "assets/cache/huggingface"), "HF_HUB_OFFLINE": "1",
                "TRANSFORMERS_OFFLINE": "1", "XLA_PYTHON_CLIENT_PREALLOCATE": "false"})
    cache_environment(env, ROOT)
    env["TORCH_EXTENSIONS_DIR"] = str(ROOT / "assets/cache/torch/extensions")
    env["PATH"] = str(ROOT / Path(MODEL_PYTHON[model]).parent) + os.pathsep + env.get("PATH", "")
    if model == "chai1":
        env["CHAI_DOWNLOADS_DIR"] = str(ROOT / "assets/models/germinal/chai/downloads")
    return env


def predict_shard(root, request, output, model, seed, config, cancel=None):
    directory = output / "predictions" / model / f"seed-{seed}"
    directory.mkdir(parents=True, exist_ok=True)
    completed = directory / "result.json"
    if completed.is_file():
        result = read_json(completed)
        if result["status"] == "completed" and result["seed"] == seed and result["model"] == model:
            return completed
        raise ValueError(f"Different completed prediction already exists: {completed}")
    attempt = directory / f"attempt-{len(list(directory.glob('attempt-*'))) + 1:02d}"
    shard_request = directory / f"request-{attempt.name}.json"
    write_json(shard_request, read_json(request) | {"model": model, "seed": seed})
    argv = [str(ROOT / MODEL_PYTHON[model]), "-m", "biology.v5_predict",
            "--request", str(shard_request), "--output", str(attempt)]
    env = _environment(root, model)
    with gpu_lease(root, config["gpu_ids"], None, config["minimum_free_gpu_mb"], cancel=cancel) as gpu:
        env["CUDA_VISIBLE_DEVICES"] = str(gpu)
        process = run_process(argv, ROOT, directory / f"process-{attempt.name}", 10800, env=env, cancel=cancel)
    if process["status"] != "completed":
        raise RuntimeError(f"{model} seed {seed} {process['status']}; see {directory / f'process-{attempt.name}/stderr.log'}")
    result_path = attempt / "result.json"
    if not result_path.is_file():
        raise ValueError("Prediction exited without its required result")
    result = read_json(result_path)
    write_json(completed, result)
    return completed


def _geometry_init(seed):
    import pyrosetta as pr
    pr.init(f"-mute all -constant_seed -jran {seed}")


def measure_one(root, representative, job, output, calculator):
    from biology.v5_metrics import measure
    base = output / "measurements" / safe_id(job["id"]) / representative["model"] / f"seed-{representative['seed']}"
    base.mkdir(parents=True, exist_ok=True)
    final = base / "result.json"
    if final.is_file():
        row = read_json(final)
        if row["id"] == job["id"] and row["model"] == representative["model"] and row["seed"] == representative["seed"]:
            return row
        raise ValueError(f"Different measurement already exists: {final}")
    started_at, started = now(), time.perf_counter()
    attempt = base / f"attempt-{len(list(base.glob('attempt-*'))) + 1:02d}"
    path = measure(root, representative, job, job["target"], job["protocol"], calculator, attempt)
    row = read_json(path)
    row.update({"started_at": started_at, "finished_at": now(),
                "elapsed_seconds": round(time.perf_counter() - started, 3)})
    write_json(final, row)
    return row


def run(request_path, output, models, seeds, workers, geometry_workers):
    request = read_json(request_path)
    reward, jobs = request["reward"], request["jobs"]
    config = load_config()
    check_configuration(reward)
    unknown = set(models) - set(MODEL_PYTHON)
    if unknown:
        raise ValueError(f"Unknown models: {sorted(unknown)}")
    recorded = output / "request.json"
    if recorded.is_file() and read_json(recorded) != request:
        raise ValueError("This output directory already belongs to a different V5 request")
    write_json(recorded, request)
    cancel, handlers = install_cancellation()
    errors = []
    started_at, started = now(), time.perf_counter()
    try:
        by_id = {job["id"]: job for job in jobs}
        pending_measurements = {}
        geometry_pool = (ProcessPoolExecutor(max_workers=geometry_workers, initializer=_geometry_init,
                                            initargs=(jobs[0]["protocol"]["rosetta_seed"],))
                         if geometry_workers > 1 else None)
        if geometry_pool is None:
            _geometry_init(jobs[0]["protocol"]["rosetta_seed"])

        def measurement_error(row, job, exc):
            errors.append({"id": job["id"], "model": row["model"], "seed": row["seed"], "error": str(exc)})
            print(f"MEASUREMENT_ERROR {job['id']} {row['model']} {row['seed']}: {exc}", flush=True)

        def collect_measurement(future):
            row, job = pending_measurements.pop(future)
            try:
                future.result()
            except Exception as exc:
                measurement_error(row, job, exc)

        def submit_measurement(row, job):
            while len(pending_measurements) >= geometry_workers * 2:
                done, _ = wait(pending_measurements, return_when=FIRST_COMPLETED)
                for future in done:
                    collect_measurement(future)
            if geometry_pool is None:
                try:
                    measure_one(ROOT, row, job, output, config["calculator"])
                except Exception as exc:
                    measurement_error(row, job, exc)
            else:
                future = geometry_pool.submit(measure_one, ROOT, row, job, output, config["calculator"])
                pending_measurements[future] = (row, job)

        try:
            shards = [(model, seed) for model in models for seed in seeds]
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = {pool.submit(predict_shard, ROOT, request_path, output, model, seed, config, cancel): (model, seed)
                           for model, seed in shards}
                for future in as_completed(futures):
                    model, seed = futures[future]
                    try:
                        path = future.result()
                        print(f"PREDICTED {model} {seed}: {path}", flush=True)
                        for row in read_json(path)["representatives"]:
                            if row["id"] not in by_id:
                                raise ValueError(f"Unknown candidate in prediction: {row['id']}")
                            submit_measurement(row, by_id[row["id"]])
                    except Exception as exc:
                        errors.append({"model": model, "seed": seed, "error": str(exc)})
                        print(f"PREDICTION_ERROR {model} {seed}: {exc}", flush=True)
            while pending_measurements:
                done, _ = wait(pending_measurements, return_when=FIRST_COMPLETED)
                for future in done:
                    collect_measurement(future)
        finally:
            if geometry_pool is not None:
                geometry_pool.shutdown()
        candidates = []
        for job in jobs:
            model_rows = []
            for model in MODEL_PYTHON:
                seed_rows = []
                for seed in seeds:
                    path = output / "measurements" / safe_id(job["id"]) / model / f"seed-{seed}/result.json"
                    seed_rows.append(read_json(path) if path.is_file() else {"seed": seed, "status": "incomplete"})
                model_rows.append({"model": model, "seeds": seed_rows})
            candidates.append(evaluate_candidate(reward, job["id"], model_rows))
        result = summarize(reward, candidates)
        prediction_provenance = {}
        for model in models:
            prediction_provenance[model] = {}
            for seed in seeds:
                path = output / "predictions" / model / f"seed-{seed}/result.json"
                if path.is_file():
                    record = read_json(path)
                    prediction_provenance[model][str(seed)] = {
                        "model_version": record.get("model_version"), "parameters": record.get("parameters"),
                        "result_sha256": file_hash(path)}
        result.update({"expected_models": models, "expected_seeds": seeds, "errors": errors,
                       "started_at": started_at, "finished_at": now(),
                       "elapsed_seconds": round(time.perf_counter() - started, 3),
                       "execution_mode": "stream_predictions_to_bounded_geometry_workers",
                       "max_pending_measurements": geometry_workers * 2,
                       "threshold_policy": reward["ensemble"]["pilot_threshold_policy"],
                       "physiological_modifications": "not_modeled", "request_sha256": digest(request),
                       "reward_sha256": digest(reward),
                       "candidate_sha256": digest([{"id": job["id"], "sequence": job["sequence"],
                                                    "source_structure_sha256": job["source_structure_sha256"]} for job in jobs]),
                       "prediction_provenance": prediction_provenance})
        write_json(output / "summary.json", result)
        rows = [seed | {"id": candidate["id"], "model": model["model"]}
                for candidate in candidates for model in candidate["models"] for seed in model["seeds"]]
        names = ["id", "model", "seed", "status", "clash_status"] + [rule["name"] for rule in reward["rules"]]
        with (output / "seed-metrics.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=names)
            writer.writeheader()
            for row in rows:
                writer.writerow({name: row.get(name, row.get("metrics", {}).get(name)) for name in names})
        print(json.dumps({key: value for key, value in result.items() if key != "candidates"}, ensure_ascii=False, indent=2))
        return result
    finally:
        restore_handlers(handlers)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-request", type=Path, help="Existing reward request providing target/protocol/candidates")
    parser.add_argument("--candidates", type=Path, help="Optional source-request-relative candidate subset")
    parser.add_argument("--request", type=Path, help="Previously prepared V5 request")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--models", default=",".join(MODEL_PYTHON))
    parser.add_argument("--seeds", default=",".join(str(20260929 + i) for i in range(5)))
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--geometry-workers", type=int, default=4)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args(argv)
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.request:
        request_path = args.request
    else:
        if not args.source_request:
            parser.error("--source-request or --request is required")
        request_path = args.output / "request.json"
        prepare(args.source_request, args.output, args.candidates)
    if not args.prepare_only:
        result = run(request_path, args.output, args.models.split(","), [int(seed) for seed in args.seeds.split(",")],
                     args.workers, args.geometry_workers)
        return 1 if result["errors"] else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
