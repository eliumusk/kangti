"""Judge externally measured metrics. Missing data never counts as passing."""
import math
import operator

from kernel.utils import digest

OPS = {"gt": operator.gt, "ge": operator.ge, "lt": operator.lt,
       "le": operator.le, "eq": operator.eq}

# Only one contract is in force: v2 binds the report to the candidates, the
# target and the reward snapshot, so a report cannot be replayed out of context.
CONTRACT_VERSION = 2


def passes(rule, value, default_precision=None):
    """Whether a finite metric clears a rule, using exactly evaluate()'s rounding.

    Single source of truth for the comparison, so the measurement funnel's
    short-circuit and the final verdict can never disagree.
    """
    precision = rule.get("rounding_decimals", default_precision)
    if precision is not None and type(value) is float:
        value = round(value, precision)
    return OPS[rule["op"]](value, rule["threshold"])


def validate_reward(config):
    if not config.get("version") or not config.get("rules"):
        raise ValueError("Reward requires a version and at least one rule")
    names = set()
    for rule in config["rules"]:
        if rule["name"] in names or rule["op"] not in OPS:
            raise ValueError("Duplicate rule or unsupported operator")
        names.add(rule["name"])
        threshold = rule["threshold"]
        if type(threshold) not in (int, float, bool) or (type(threshold) is not bool and not math.isfinite(threshold)):
            raise ValueError("Threshold must be finite numeric or boolean")
        if type(threshold) is bool and rule["op"] != "eq":
            raise ValueError("Boolean thresholds require eq")
        for bound in ("minimum", "maximum"):
            if bound in rule and (type(rule[bound]) not in (int, float) or not math.isfinite(rule[bound])):
                raise ValueError("Metric bounds must be finite numbers")
        if rule.get("minimum", -math.inf) > rule.get("maximum", math.inf):
            raise ValueError("Metric minimum exceeds maximum")
        if type(threshold) is not bool and not rule.get("minimum", -math.inf) <= threshold <= rule.get("maximum", math.inf):
            raise ValueError("Threshold outside metric scale")
        precision = rule.get("rounding_decimals")
        if precision is not None and (type(precision) is not int or not 0 <= precision <= 10):
            raise ValueError("Invalid metric-specific precision")
        if "advisory" in rule and type(rule["advisory"]) is not bool:
            raise ValueError("Rule advisory flag must be boolean")
    if config.get("contract_version") != CONTRACT_VERSION:
        raise ValueError(f"Reward contract_version must be {CONTRACT_VERSION}")
    precision = config.get("measurement_protocol", {}).get("metric_rounding_decimals")
    if precision is not None and (type(precision) is not int or not 0 <= precision <= 10):
        raise ValueError("Invalid metric rounding precision")


def evaluate(candidates, measured, config, expected_count, target):
    validate_reward(config)
    if type(expected_count) is not int or expected_count < 1:
        raise ValueError("expected_count must be positive")
    if not isinstance(candidates, list) or any(not isinstance(c, dict) or "id" not in c for c in candidates):
        raise ValueError("Candidates must be an array of objects with IDs")
    if len(candidates) > expected_count:
        raise ValueError("More candidates than the precommitted evaluation count")
    ids = [c["id"] for c in candidates]
    if any(not isinstance(i, str) or not i for i in ids) or len(ids) != len(set(ids)):
        raise ValueError("Candidate IDs must be nonempty and unique")
    # Repeated sequences would inflate the apparent rate.
    sequences = [c["sequence"] for c in candidates if c.get("sequence")]
    if len(sequences) != len(set(sequences)):
        raise ValueError("Duplicate candidate sequences")
    if config.get("candidate_kind") == "antibody":
        if len(sequences) != len(candidates) or any(not isinstance(s, str) or
                not s or set(s) - set("ACDEFGHIKLMNPQRSTVWY") for s in sequences):
            raise ValueError("Antibody candidates need canonical uppercase amino-acid sequences")
    if measured.get("reward_version") != config["version"]:
        raise ValueError("Evaluator output used a different Reward version")
    provenance = measured.get("provenance", {})
    if not provenance.get("evaluator") or not provenance.get("version"):
        raise ValueError("Evaluator provenance is required")
    if target is None:
        raise ValueError("Reward evaluation requires the evaluated target specification")
    expected_hashes = {"candidate_sha256": digest(candidates), "reward_sha256": digest(config),
                       "target_sha256": digest(target)}
    if any(provenance.get(k) != v for k, v in expected_hashes.items()):
        raise ValueError("Evaluator output does not match candidates, target or Reward snapshot")
    if config.get("measurement_protocol") and provenance.get("protocol_sha256") != digest(config["measurement_protocol"]):
        raise ValueError("Evaluator measurement protocol does not match Reward")
    for key, value in config.get("required_provenance", {}).items():
        if provenance.get(key) != value:
            raise ValueError(f"Evaluator provenance mismatch: {key}")
    observations = measured.get("candidates", [])
    observed_ids = [c["id"] for c in observations]
    if len(observed_ids) != len(set(observed_ids)) or set(observed_ids) - set(ids):
        raise ValueError("Evaluator returned duplicate or unknown candidate IDs")
    default_precision = config.get("measurement_protocol", {}).get("metric_rounding_decimals")
    by_id = {c["id"]: c for c in observations}
    rows = []
    for c in candidates:
        obs = by_id.get(c["id"], {})
        metrics, short_circuited = obs.get("metrics", {}), obs.get("short_circuited")
        failures, missing, not_evaluated, checks = [], [], [], {}
        for rule in config["rules"]:
            name, threshold = rule["name"], rule["threshold"]
            value = metrics.get(name)
            expected_model = rule.get("model")
            actual_model = obs.get("metric_models", {}).get(name)
            valid = (type(value) is bool if type(threshold) is bool else
                     type(value) in (int, float) and math.isfinite(value))
            if not valid or (expected_model and actual_model != expected_model):
                # The funnel skipped the geometry stage: this gate was never measured. It
                # still fails the candidate (the gates are a hard AND) but it is not missing
                # data, so the batch stays scoreable and the record stays explicit.
                if short_circuited and name not in metrics:
                    not_evaluated.append(name)
                    checks[name] = {"value": None, "status": "not_evaluated", "reason": "short_circuit"}
                    continue
                missing.append(name)
                checks[name] = {"value": value if valid else None, "status": "unavailable",
                                "reason": "missing_or_invalid_value" if not valid else "model_mismatch"}
                detail = obs.get("unavailable_reasons", {}).get(name)
                if isinstance(detail, str) and detail:
                    checks[name]["detail"] = detail
                continue
            if type(value) is not bool and (("minimum" in rule and value < rule["minimum"]) or
                                          ("maximum" in rule and value > rule["maximum"])):
                missing.append(name)
                checks[name] = {"value": value, "status": "unavailable", "reason": "outside_metric_scale"}
                continue
            precision = rule.get("rounding_decimals", default_precision)
            displayed = round(value, precision) if (precision is not None and type(value) is float) else value
            passed = passes(rule, value, default_precision)
            advisory = rule.get("advisory") is True
            if passed:
                check_status = "pass"
            elif advisory:
                # V4: advisory rules are measured and reported but do not gate.
                # Calibration 2026-10-25: interface_hydrophobicity>=45 rejects real
                # binders on polar epitopes (isg15's own binder sits at 26.09) and
                # is structurally unsatisfiable on rigid interfaces (gsn 28.57).
                check_status = "advisory_fail"
            else:
                check_status = "fail"
            checks[name] = {"value": displayed, "raw_value": value, "status": check_status}
            if not passed and not advisory:
                failures.append(name)
        status = "incomplete" if missing else ("fail" if (failures or not_evaluated) else "pass")
        for rule in config["rules"]:
            checks[rule["name"]].update(op=rule["op"], threshold=rule["threshold"])
        rows.append({"id": c["id"], "status": status, "failed_rules": failures,
                     "not_evaluated_rules": not_evaluated, "unavailable_rules": missing,
                     "short_circuited": short_circuited, "checks": checks})
    passed = sum(c["status"] == "pass" for c in rows)
    completed = sum(c["status"] != "incomplete" for c in rows)
    complete_batch = len(rows) == expected_count and completed == expected_count
    failed_counts = {r["name"]: sum(r["name"] in c["failed_rules"] for c in rows) for r in config["rules"]}
    short_circuit_counts = {}
    for row in rows:
        if row["short_circuited"]:
            short_circuit_counts[row["short_circuited"]] = short_circuit_counts.get(row["short_circuited"], 0) + 1
    return {"reward_version": config["version"], "reward_sha256": digest(config),
            "provenance": provenance, "expected_count": expected_count,
            "submitted_count": len(rows), "evaluated_count": completed,
            "passed_count": passed, "pass_rate": passed / expected_count if complete_batch else None,
            "complete_batch": complete_batch, "failed_rule_counts": failed_counts,
            "short_circuit_counts": short_circuit_counts,
            "candidates": rows}
