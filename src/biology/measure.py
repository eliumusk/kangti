"""The reward measurement chain: a two-stage funnel, one candidate at a time.

Stage I numbers the design, runs the pinned AF3 prediction and scores ipSAE; those are
the six gates that come out of it. The fifteen gates are a hard AND, so a candidate that
misses any of them can never pass: the geometry stage (PyRosetta relax, interface
analysis, hydrophobic layering) is then skipped and its nine gates are recorded as not
evaluated instead of being paid for. Which gates belong to which stage is declared once,
here; `rules.evaluate` reads the funnel's record, never a second copy of the split.

Measurement is a resumable queue, not one transaction. New sequence/condition keys
need AF3 predictions, so a large panel can exceed one tool call's budget. Only the
prediction subprocess holds a GPU; numbering, ipSAE and geometry do not.
`metrics.json` is therefore rewritten after every candidate, and a
later call with the same candidate list skips what is already recorded and
continues. A candidate that raised is kept as an error and never retried, so
every call makes progress and no finished prediction is ever thrown away.
"""
import importlib.metadata
from pathlib import Path
import shutil
import time

from kernel.utils import digest, file_hash, inside, read_json, safe_id, sequence_changes, write_json
from biology.af3 import confidence_metrics, inspect_structure
from biology.geometry import calculate as geometry
from biology.ipsae import calculate as ipsae
from biology.numbering import number_sequence
from biology.prediction_cache import predict_batch
from biology.rules import passes
from biology.structures import cif_to_pdb, pdb_sequences

DEFINITION_REVISION = "germinal-af3-live-pdl1-v1"
# Candidates per AF3 process. AF3 pays the same per-process startup (imports, JAX init,
# model build, weight load - measured at about 17 s) no matter how many jobs it folds, so
# batching amortises it. Small enough that one batch still fits inside a reward call's
# budget and stays easy to reason about on failure.
AF3_BATCH_SIZE = 6
RESUME_KEYS = ("candidate_sha256", "target_sha256", "reward_sha256", "protocol_sha256", "calculator_sha256")

# Which gate values Stage I (numbering + AF3 + ipSAE) produces, and which ones need
# Stage G (PyRosetta). The two sets together must be exactly the configured reward rules;
# `check_configuration` enforces that, so a contract change fails loudly rather than
# silently mislabelling a gate as "not evaluated".
INFERENCE_RULES = frozenset({"external_plddt", "external_iptm", "external_ptm", "external_pae",
                             "pdockq2", "ipsae"})
GEOMETRY_RULES = frozenset({"sc_rmsd", "clashes", "interface_shape_comp", "interface_hbonds",
                            "surface_hydrophobicity", "interface_hydrophobicity",
                            "binder_near_hotspot", "cdr3_hotspot_contacts", "percent_interface_cdr"})


def validate_design(candidate, target, source):
    sequence = candidate.get("sequence")
    if not isinstance(sequence, str) or not sequence or set(sequence) - set("ACDEFGHIKLMNPQRSTVWY"):
        raise ValueError("Expected a canonical VHH amino-acid sequence")
    if pdb_sequences(source) != {"A": target["chain_sequences"]["A"], "B": sequence}:
        raise ValueError("Design coordinates do not match candidate and target sequences")
    original = target.get("seed_binder_sequence", "")
    return ([f"{a}{i}{b}" for i, a, b in sequence_changes(original, sequence)]
            if len(original) == len(sequence) else ["different_length_from_reference"])


def cached_numbering(root, request, sequence, directory, cancel):
    from biology.prediction_cache import locked, read_entry, write_entry
    cache = Path(request['workspace']) / 'artifacts/prediction-cache/numbering'
    key = digest({'sequence': sequence,
                  'numbering': {k: v for k, v in request['toolbox'].items() if k.startswith('numbering_')},
                  'implementation': file_hash(Path(__file__).with_name('numbering.py'))})
    with locked(cache, [key], cancel):
        path = cache / key / 'numbering.json'
        entry = read_entry(path)
        if entry is None:
            annotation = number_sequence(root, request['toolbox'], sequence, directory)
            entry = {'annotation': annotation, 'files': {}}
            write_entry(path, entry)
        write_json(directory / 'numbering.json', entry['annotation'])
        return entry['annotation']


def prediction_metrics(root, cfg, predicted, directory, target, candidate, cancel):
    from biology.prediction_cache import locked, read_entry, write_entry
    paths = predicted['paths']
    base = paths['structure'].parent
    key = digest({'prediction_id': predicted['prediction_id'], 'ipsae': cfg['ipsae'],
                  'measurement': file_hash(__file__),
                  'confidence': file_hash(Path(__file__).with_name('af3.py')),
                  'ipsae_adapter': file_hash(Path(__file__).with_name('ipsae.py'))})
    with locked(base, [key], cancel):
        manifest = base / (key + '-metrics.json')
        entry = read_entry(manifest)
        if entry is None:
            full = read_json(paths['full_data'])
            values, missing = confidence_metrics(full, read_json(paths['summary']))
            if missing:
                raise ValueError('AF3 result lacks required native confidence values')
            info = inspect_structure(paths['structure'], full)
            if info['protein_sequences'] != {'A': target['chain_sequences']['A'], 'B': candidate['sequence']}:
                raise ValueError('AF3 output chains/sequences do not match the submitted task')
            pair, details = ipsae(root, cfg['ipsae'], paths, directory / 'ipsae', 'A', 'B')
            values.update(pair)
            if set(values) != INFERENCE_RULES:
                raise ValueError('Inference stage did not compute precisely the inference gates')
            table = base / (key + '-ipsae.txt')
            shutil.copyfile(details['table'], table)
            details = details | {'table': str(table)}
            entry = {'metrics': values, 'ipsae': details,
                     'files': {'ipsae_table': {'path': table.name, 'sha256': file_hash(table)}}}
            write_entry(manifest, entry)
        return dict(entry['metrics']), entry['ipsae']


def infer_batch(root, request, target, protocol, batch, af3_directory, cancel=None):
    """Stage I for one batch, as `[(candidate, directory, inference or error), ...]`.

    Numbering and ipSAE are cached independently of design coordinates; AF3 batches
    only missing sequence/condition keys. Design validation remains per submission.
    A candidate that fails before or after the shared prediction comes back as an error
    and never takes the rest of the batch down.
    """
    cfg, outcomes = request["calculator"], {}
    prepared = []
    for candidate, directory in batch:
        try:
            design = directory / "design.pdb"
            shutil.copyfile(inside(request["workspace"], candidate["structure_file"]), design)
            changes = validate_design(candidate, target, design)
            annotation = cached_numbering(root, request, candidate['sequence'], directory, cancel)
            prepared.append({"candidate": candidate, "directory": directory, "design": design,
                "changes": changes,
                "geometry_target": target | {key: annotation[key] for key in ("cdr_positions", "cdr3_positions")}})
        except Exception as exc:
            outcomes[candidate["id"]] = exc
    if prepared:
        try:
            results, process = predict_batch(root, cfg, protocol, target,
                [(safe_id(p["candidate"]["id"]), p["candidate"]) for p in prepared], af3_directory,
                Path(request['workspace']) / 'artifacts/prediction-cache/af3',
                cancel=cancel, execution=request.get("execution"))
            failure = None
        except Exception as exc:
            results, process, failure = {}, None, exc
        for p in prepared:
            candidate, directory = p["candidate"], p["directory"]
            try:
                if failure is not None:
                    raise failure
                name = safe_id(candidate["id"])
                predicted = results[name]
                paths = predicted["paths"]
                values, pair_details = prediction_metrics(root, cfg, predicted, directory, target, candidate, cancel)
                prediction = directory / "prediction.pdb"
                cif_to_pdb(paths["structure"], prediction)
                outcomes[candidate["id"]] = {"metrics": values,
                    "metric_models": {gate: "AF3" for gate in values},
                    "artifact_provenance": {"mutations": p["changes"], "design_sha256": file_hash(p["design"]),
                        "af3_files": {key: {"path": str(path), "sha256": file_hash(path)} for key, path in paths.items()},
                        "ranking": results[name]["ranking"],
                        "prediction_elapsed_seconds": 0. if predicted['prediction_reused'] else process['elapsed_seconds'],
                        "origin_prediction_elapsed_seconds": predicted['prediction_elapsed_seconds'],
                        "prediction_id": predicted['prediction_id'],
                        "prediction_cache_key": predicted['cache_key'],
                        "prediction_reused": predicted['prediction_reused'],
                        "prediction_reused_from": predicted['prediction_reused_from'],
                        "input_type": "sequence_only",
                        "prediction_executed_this_call": not predicted['prediction_reused'],
                        "af3_batch_size": predicted['af3_batch_size'], "ipsae": pair_details},
                    "design": p["design"], "prediction": prediction, "geometry_target": p["geometry_target"]}
            except Exception as exc:
                outcomes[candidate["id"]] = exc
    return [(candidate, directory, outcomes[candidate["id"]]) for candidate, directory in batch]


def geometry_candidate(root, protocol, directory, design, prediction, geometry_target, cache_directory=None):
    """Stage G: PyRosetta relax and interface analysis, the nine geometry gate values."""
    return geometry(root, design, prediction, geometry_target, protocol, directory / "geometry",
                    cache_directory=cache_directory)


def _geometry_worker_boot(seed):
    """Pool initializer: PyRosetta must be up before the first relax lands."""
    import pyrosetta as pr
    pr.init(f"-mute all -constant_seed -jran {seed}")


def _geometry_worker(job):
    """One candidate's Stage G in a pool process; the job is plain picklable data.

    Determinism does not depend on the worker or the order: `geometry.calculate`
    re-seeds the RNG per candidate, so a pooled relax bit-matches the serial one.
    """
    root, protocol, directory, design, prediction, geometry_target, cache_directory = job
    return geometry_candidate(root, protocol, Path(directory), Path(design),
                              Path(prediction), geometry_target, cache_directory)


def _geometry_pool(workers, seed):
    """The Stage G process pool, or None for the serial in-process path."""
    if workers <= 1:
        return None
    import multiprocessing as mp
    # spawn, not fork: a forked child would inherit this process's PyRosetta state.
    return mp.get_context("spawn").Pool(processes=workers,
                                        initializer=_geometry_worker_boot, initargs=(seed,))


def inference_clears(request, protocol, values):
    """True while Stage I still leaves the candidate able to pass the full contract."""
    return all(passes(rule, values[rule["name"]], protocol.get("metric_rounding_decimals"))
               for rule in request["reward"]["rules"] if rule["name"] in INFERENCE_RULES)


def assemble_candidate(root, request, protocol, candidate, directory, inference):
    """Stage I is done: short-circuit if it already fails, otherwise add Stage G."""
    observation = {"id": candidate["id"], "metrics": inference["metrics"],
                   "metric_models": inference["metric_models"],
                   "artifact_provenance": inference["artifact_provenance"]}
    if not inference_clears(request, protocol, inference["metrics"]):
        observation["short_circuited"] = "stage_i"
        return observation
    structural, details = geometry_candidate(root, protocol, directory, inference["design"],
                                             inference["prediction"], inference["geometry_target"],
                                             Path(request['workspace']) / 'artifacts/prediction-cache/geometry')
    observation["metrics"].update(structural)
    observation["artifact_provenance"]["geometry"] = details
    return observation


def provenance(request):
    cfg, reward = request["calculator"], request["reward"]
    return {"evaluator": "germinal-af3-live", "version": "1.0.0", "definition_revision": DEFINITION_REVISION,
        "candidate_sha256": digest(request["candidates"]), "target_sha256": digest(request["target"]),
        "reward_sha256": digest(reward), "protocol_sha256": digest(reward["measurement_protocol"]),
        "calculator_sha256": digest(cfg), "prediction_executed": True,
        "prediction_executed_meaning": "AF3 evidence was computed at origin; see each candidate's prediction_reused for this call",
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
    if INFERENCE_RULES | GEOMETRY_RULES != {rule["name"] for rule in reward["rules"]}:
        raise ValueError("Reward rules do not match the inference/geometry stage partition")
    if cfg["definition_revision"] != DEFINITION_REVISION or reward["required_provenance"]["definition_revision"] != DEFINITION_REVISION:
        raise ValueError("Live calculator definition revision mismatch")
    if protocol["predictor"] != "AF3" or protocol["sample_selection"] != "best" or protocol["relax_mode"] != "single" or protocol["msa_mode"] not in ("none", "target") or protocol["templates"] != "none":
        raise ValueError("Unsupported live pilot prediction protocol")
    if (protocol["ipsae_pae_cutoff"], protocol["ipsae_distance_cutoff"]) != (cfg["ipsae"]["pae_cutoff"], cfg["ipsae"]["distance_cutoff"]):
        raise ValueError("ipSAE configuration and Reward protocol disagree")
    if importlib.metadata.version("pyrosetta") != cfg["pyrosetta_version"]:
        raise ValueError("PyRosetta environment differs from the pinned version")


def run(root, request, output, budget_seconds=None):
    """Measure the queue with the two stages one step out of phase.

    Stage I runs on a worker thread, a batch of candidates per pinned AF3 process (so the
    per-process startup is amortised); Stage G is PyRosetta here on the main thread. The
    next batch's prediction is already in flight while the current batch's geometry runs,
    so the CPU work hides behind the GPU wait. The queue stays resumable and `metrics.json`
    keeps its single writer.
    """
    import pyrosetta as pr
    from concurrent.futures import ThreadPoolExecutor
    from kernel.process import install_cancellation, restore_handlers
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

    def budget_allows(count):
        # Only start `count` more candidates if the whole batch still fits in the budget,
        # plus one average candidate of slack so the running batch is never cut off.
        if deadline is None:
            return True
        elapsed = time.monotonic() - started
        average = elapsed / measured_here if measured_here else 0.0
        return time.monotonic() + (count + 1) * average <= deadline

    # Stage I now runs on a worker thread, where `run_process` cannot arm its main-thread
    # SIGTERM relay. Arm cancellation here on the main thread and hand the event down, so an
    # interrupt still kills the AF3 child instead of orphaning it on the GPU.
    cancel, handlers = install_cancellation()
    # Stage G is a ~100 s single-core PyRosetta relax per candidate and dominates the wall
    # clock once AF3 is batched. toolbox["geometry_workers"] > 1 moves it to a process pool
    # (opt-in; absent means the historical serial path, bit-identical). metrics.json keeps
    # its single writer: pool results are collected only here on the main thread.
    geometry_workers = int((request.get("toolbox") or {}).get("geometry_workers", 1) or 1)
    geometry_pool = _geometry_pool(geometry_workers, protocol["rosetta_seed"])
    inflight = {}
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            def start():
                # A budgeted call opens with a single-candidate batch - commit a whole batch
                # only once we have measured what one candidate actually costs.
                limit = 1 if deadline is not None and not measured_here else AF3_BATCH_SIZE
                batch = []
                while queue and len(batch) < limit and budget_allows(len(batch) + 1):
                    candidate = queue.pop(0)
                    directory = output.parent / "candidates" / safe_id(candidate["id"])
                    if directory.exists():
                        # Only a hard timeout leaves a directory with no record: that is a draft, not evidence.
                        shutil.rmtree(directory)
                    directory.mkdir(parents=True)
                    batch.append((candidate, directory))
                if not batch:
                    return None
                af3 = output.parent / "af3" / safe_id(batch[0][0]["id"])
                if af3.exists():
                    shutil.rmtree(af3)
                return pool.submit(infer_batch, root, request, target, protocol, batch, af3, cancel)

            def collect_geometry(block=False):
                """Fold finished Stage G results into the observations, in completion order."""
                nonlocal state
                for future in list(inflight):
                    if not block and not future.ready():
                        continue
                    structural, details = future.get()
                    observation = inflight.pop(future)
                    observation["metrics"].update(structural)
                    observation["artifact_provenance"]["geometry"] = details
                    observations.append(observation)
                    state = measurement(request, observations, [c["id"] for c in queue])
                    write_json(output, state)

            ahead = start()
            while ahead is not None:
                # Each entry is (candidate, directory, inference) - inference is an exception
                # for a candidate that failed, so one bad design never takes the batch down.
                results = ahead.result()
                measured_here += len(results)
                # Start the next batch now: its GPU wait overlaps the geometry below.
                # On cancellation, stop feeding the queue and just drain what is in flight.
                ahead = start() if not cancel.is_set() else None
                for candidate, directory, inference in results:
                    if isinstance(inference, Exception):
                        observation = {"id": candidate["id"], "metrics": {},
                                       "error": f"{type(inference).__name__}: {inference}"}
                        observations.append(observation)
                    elif geometry_pool is None:
                        observation = assemble_candidate(root, request, protocol, candidate, directory, inference)
                        observations.append(observation)
                    else:
                        observation = {"id": candidate["id"], "metrics": dict(inference["metrics"]),
                                       "metric_models": inference["metric_models"],
                                       "artifact_provenance": inference["artifact_provenance"]}
                        if not inference_clears(request, protocol, observation["metrics"]):
                            observation["short_circuited"] = "stage_i"
                            observations.append(observation)
                        else:
                            job = (str(root), protocol, str(directory),
                                   str(inference["design"]), str(inference["prediction"]),
                                   inference["geometry_target"],
                                   str(Path(request['workspace']) / 'artifacts/prediction-cache/geometry'))
                            inflight[geometry_pool.apply_async(_geometry_worker, (job,))] = observation
                    state = measurement(request, observations, [c["id"] for c in queue])
                    write_json(output, state)
                collect_geometry()
                if cancel.is_set():
                    break
            collect_geometry(block=True)
        return state
    finally:
        if geometry_pool is not None:
            # On cancellation the running relaxes are drafts, not evidence: drop them fast.
            (geometry_pool.terminate if cancel.is_set() else geometry_pool.close)()
            geometry_pool.join()
        restore_handlers(handlers)
