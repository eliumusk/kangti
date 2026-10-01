"""Published artifact reference reproduction; separate from production inference."""
import argparse
import platform
from pathlib import Path
from kangti.records.events import EventLog
from kangti.records.inputs import file_hash
from kangti.io import digest, read_json, safe_id, write_json, inside, now
from kangti.scoring.rules import evaluate
from kangti.scoring.protocol import verified_file
from kangti.scoring.metrics.af3 import confidence_metrics, inspect_structure, validate_full_data
from kangti.scoring.metrics.ipsae import calculate, read_table, select_pair

DEFINITION_REVISION = "af3-artifact-replay-v1"


def load_prediction(root, calculator, candidate, target):
    catalog = read_json(verified_file(root, calculator["catalog"]))
    name = candidate.get("prediction_id")
    if name not in catalog["predictions"]:
        raise ValueError("Candidate must reference an evaluator-registered prediction_id")
    entry = catalog["predictions"][name]
    if entry["model"] != "AF3" or entry["target_id"] != target["id"]:
        raise ValueError("Registered predictor or target does not match")
    paths = {key: verified_file(root, record) for key, record in entry["files"].items()}
    full = read_json(paths["full_data"])
    validate_full_data(full)
    info = inspect_structure(paths["structure"], full, calculator.get("modified_residue_parents"))
    binder = target["binder_chain"]
    if info["protein_sequences"].get(binder) != candidate.get("sequence"):
        raise ValueError("Submitted sequence does not match registered predicted binder")
    requested = target["chain_sequences"]
    if not requested or binder in requested or set(info["protein_sequences"]) != set(requested) | {binder}:
        raise ValueError("Requested target/binder protein chains do not match prediction")
    if any(info["protein_sequences"].get(chain) != sequence for chain, sequence in requested.items()):
        raise ValueError("Target construct sequence does not match registered prediction")
    expected_mods = target.get("modifications", []) + candidate.get("modifications", [])
    sort_mods = lambda xs: sorted(xs, key=lambda x: (x["chain"], x["position"], x["ccd"]))
    if sort_mods(info["modifications"]) != sort_mods(expected_mods):
        raise ValueError("Requested residue modifications do not match registered prediction")
    # Germinal's default last-row shortcut is ambiguous for multiple protein interfaces.
    if len(requested) != 1:
        raise ValueError("This replay protocol supports one target chain and one binder chain")
    return entry, paths, full, info


def run(root, request, output):
    root, output = Path(root).resolve(), Path(output).resolve()
    cfg = request["calculator"]
    if cfg["mode"] != "af3_artifact_replay" or request["reward"]["measurement_protocol"]["sample_selection"] != "provided_sample":
        raise ValueError("Replay requires an explicit provided-sample diagnostic protocol")
    protocol = request["reward"]["measurement_protocol"]
    if cfg["definition_revision"] != DEFINITION_REVISION or protocol["predictor"] != "AF3":
        raise ValueError("Unsupported calculator definition or predictor")
    if request["reward"].get("training_admission_allowed") is not False:
        raise ValueError("Diagnostic artifact replay must not admit training examples")
    if protocol["relax_mode"] != "not_performed":
        raise ValueError("Artifact replay does not perform relaxation")
    if (protocol["ipsae_pae_cutoff"], protocol["ipsae_distance_cutoff"]) != (cfg["ipsae"]["pae_cutoff"], cfg["ipsae"]["distance_cutoff"]):
        raise ValueError("Calculator cutoffs disagree with the Reward protocol")
    observations = []
    for candidate in request["candidates"]:
        entry, paths, full, info = load_prediction(root, cfg, candidate, request["target"])
        summary = read_json(paths["summary"]) if "summary" in paths else None
        values, missing = confidence_metrics(full, summary)
        pair, detail = calculate(root, cfg["ipsae"], paths,
                                output.parent / "raw-metrics" / safe_id(candidate["id"]),
                                next(iter(request["target"]["chain_sequences"])), request["target"]["binder_chain"])
        values.update(pair)
        for rule in request["reward"]["rules"]:
            if rule["name"] not in values:
                reason = ("antibody_CDR_and_hotspot_context_not_defined" if rule["name"] in
                          {"binder_near_hotspot", "cdr3_hotspot_contacts", "percent_interface_cdr"} else
                          "design_structure_and_validated_RMSD_calculator_missing" if rule["name"] == "sc_rmsd" else
                          "relaxed_structure_and_validated_PyRosetta_calculator_missing")
                missing.setdefault(rule["name"], reason)
        observations.append({"id": candidate["id"], "metrics": values,
            "metric_models": {k: "AF3" for k in values}, "unavailable_reasons": missing,
            "artifact_provenance": {"prediction_id": candidate["prediction_id"], "files": entry["files"],
                                    "selection": entry["selection"], "structure_info": info, "ipsae": detail}})
    import numpy
    import Bio
    measured = {"reward_version": request["reward"]["version"], "provenance": {
        "evaluator": "af3-artifact-replay", "version": "1.0.0", "definition_revision": DEFINITION_REVISION,
        "candidate_sha256": digest(request["candidates"]), "target_sha256": digest(request["target"]),
        "reward_sha256": digest(request["reward"]), "protocol_sha256": digest(protocol),
        "calculator_sha256": digest(cfg), "runtime": {"python": platform.python_version(),
            "numpy": numpy.__version__, "biopython": Bio.__version__},
        "prediction_executed": False, "measurement_mode": "published_prediction_artifact_replay"},
        "candidates": observations}
    write_json(output, measured)
    return measured




def verify_reference(root, config_path, run_dir):
    root, run_dir = Path(root).resolve(), Path(run_dir).resolve()
    run_dir.mkdir(parents=True, exist_ok=False)
    events = EventLog(run_dir / "events.jsonl")
    events.emit("reference_verification_started")
    try:
        cfg = read_json(inside(root, config_path))
        write_json(run_dir / "verification-config.json", cfg)
        loaded = {name: read_json(verified_file(root, cfg[name]))
                  for name in ("calculator", "reward", "target", "candidates")}
        request = {**loaded, "expected_count": len(loaded["candidates"])}
        if len(request["candidates"]) != 1:
            raise ValueError("This reference verifier expects exactly one published candidate")
        write_json(run_dir / "request.json", request)
        code_hashes = {str(p.relative_to(root)): file_hash(p) for p in sorted((root / "kangti").rglob("*.py"))}
        write_json(run_dir / "source-files.json", code_hashes)
        reference = select_pair(read_table(verified_file(root, cfg["published_table"])),
                                next(iter(request["target"]["chain_sequences"])), request["target"]["binder_chain"])
        measured = run(root, request, run_dir / "metrics.json")
        report = evaluate(request["candidates"], measured, request["reward"], 1, target=request["target"])
        write_json(run_dir / "reward-report.json", report)
        obs, checks = measured["candidates"][0], {}
        for name, spec in cfg["expected_metrics"].items():
            expected, actual = float(reference[spec["column"]]), obs["metrics"][name]
            tolerance = spec["absolute_tolerance"]
            if type(tolerance) not in (int, float) or not 0 <= tolerance < 0.01:
                raise ValueError("Invalid reference tolerance")
            checks[name] = {"expected": expected, "actual": actual, "absolute_error": abs(actual - expected),
                            "absolute_tolerance": tolerance, "matched": abs(actual - expected) <= tolerance}
        missing = sorted(report["candidates"][0]["unavailable_rules"])
        contract_ok = (missing == sorted(cfg["expected_missing_metrics"]) and report["pass_rate"] is None
                       and not report["complete_batch"] and not report["training_admission_allowed"])
        current_row = obs["artifact_provenance"]["ipsae"]["selected_row"]
        excluded = {name: {"published": reference[name], "recalculated": current_row[name], "reason": reason}
                    for name, reason in cfg["out_of_scope_columns"].items()}
        success = contract_ok and all(x["matched"] for x in checks.values())
        summary = {"status": "verified_partial_metrics" if success else "failed",
                   "time": now(), "scope": "public_protein_reference_not_antibody_validation",
                   "prediction_executed": False, "request_sha256": digest(request),
                   "source_manifest_sha256": digest(code_hashes), "published_score_checks": checks,
                   "computed_metrics": obs["metrics"], "missing_metrics": missing,
                   "incomplete_contract_verified": contract_ok, "pass_rate": report["pass_rate"],
                   "training_admission_allowed": report["training_admission_allowed"],
                   "out_of_scope_columns": excluded, "runtime": measured["provenance"]["runtime"]}
        write_json(run_dir / "verification-report.json", summary)
        events.emit("reference_verification_finished", status=summary["status"], computed=len(obs["metrics"]), missing=len(missing))
        if not success:
            raise ValueError("Reference verification failed; inspect verification-report.json")
        return summary
    except Exception as exc:
        events.emit("reference_verification_failed", error=str(exc))
        write_json(run_dir / "failure.json", {"error_type": type(exc).__name__, "error": str(exc)})
        raise


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--config", default="research/configs/verification/ipsae-reference.json")
    parser.add_argument("--run-dir", required=True)
    args = parser.parse_args()
    print(verify_reference(args.root, args.config, args.run_dir))


if __name__ == "__main__":
    main()
