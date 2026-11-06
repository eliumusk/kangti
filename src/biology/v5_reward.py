"""V5 experimental ensemble gates; no model score is a wet-lab binding label."""
from collections import Counter
import math

from biology.rules import passes


def model_names(reward):
    return [entry["name"] for entry in reward["ensemble"]["models"]]


def check_configuration(reward):
    ensemble = reward["ensemble"]
    names = model_names(reward)
    if len(names) != 5 or len(set(names)) != 5:
        raise ValueError("V5 requires exactly five distinct models")
    if ensemble["seeds_per_model"] != 5 or ensemble["representative_structure_count"] != 25:
        raise ValueError("V5 requires five representative structures per model")
    if ensemble["minimum_available_models"] != len(names):
        raise ValueError("A complete V5 verdict requires all five models")
    expected = {entry["name"] for entry in reward["diagnostic_metrics"]}
    local = {"interface_pae", "hotspot_pae", "interface_plddt", "cdr3_plddt"}
    clash_zones = {"clashes_interface", "clashes_core", "clashes_peripheral_flexible"}
    if expected != local | clash_zones or clash_zones & {rule["name"] for rule in reward["rules"]}:
        raise ValueError("V5 diagnostic contract is incomplete")
    if any(rule.get("advisory") is not True for rule in reward["rules"]
           if rule["name"] in reward["not_hard_gates"] and rule["name"] != "binder_score"):
        raise ValueError("An advisory V5 rule cannot silently become a hard gate")


def _valid(value, threshold):
    return (type(value) is bool if type(threshold) is bool
            else type(value) in (int, float) and math.isfinite(value))


def clash_counts(pairs, interface, core):
    """Classify (chain, residue, chain, residue) pairs using the stated precedence."""
    counts = {"interface": 0, "core": 0, "peripheral_flexible": 0}
    locations = []
    for first, second in pairs:
        a, i, b, j = first[0], int(first[1]), second[0], int(second[1])
        if (a, i) in interface or (b, j) in interface:
            location = "interface"
        elif (a, i) in core or (b, j) in core:
            location = "core"
        else:
            location = "peripheral_flexible"
        counts[location] += 1
        locations.append({"residues": [[a, i], [b, j]], "location": location})
    return counts, locations


def evaluate_seed(reward, metrics, precision=None):
    failures, unavailable, advisory_failures, checks = [], [], [], {}
    for rule in reward["rules"]:
        name = rule["name"]
        value = metrics.get(name)
        if not _valid(value, rule["threshold"]):
            unavailable.append(name)
            checks[name] = {"value": value, "status": "unavailable"}
            continue
        passed = passes(rule, value, precision)
        advisory = rule.get("advisory") is True
        status = "pass" if passed else "advisory_fail" if advisory else "fail"
        checks[name] = {"value": value, "op": rule["op"], "threshold": rule["threshold"], "status": status}
        if not passed:
            (advisory_failures if advisory else failures).append(name)
    clashes = [metrics.get(f"clashes_{zone}") for zone in ("interface", "core", "peripheral_flexible")]
    if not all(type(value) is int and value >= 0 for value in clashes):
        status, clash_status = "incomplete", "unavailable"
    else:
        structural_bad = clashes[0] > 0 or clashes[1] > 0 or "sc_rmsd" in failures
        if structural_bad:
            clash_status = "bad"
        elif not clashes[2]:
            clash_status = "clean"
        else:
            stable = not {"binder_near_hotspot", "cdr3_hotspot_contacts", "sc_rmsd"} & set(failures)
            clash_status = "clean_with_local_issue" if stable else "uncertain"
        status = "incomplete" if unavailable else "fail" if failures else "pass"
    return {"status": status, "clash_status": clash_status,
            "structural_bad": clash_status == "bad", "failed_rules": failures,
            "unavailable_rules": unavailable, "advisory_failures": advisory_failures,
            "checks": checks}


def evaluate_model(reward, model, seeds):
    required = reward["ensemble"]["seeds_per_model"]
    by_seed = {row["seed"]: row for row in seeds}
    if len(by_seed) != len(seeds) or len(seeds) > required:
        raise ValueError("Each model must have one representative per distinct precommitted seed")
    missing = [seed for seed in sorted(by_seed) if by_seed[seed].get("status") != "completed"]
    completed = [by_seed[seed] for seed in sorted(by_seed) if seed not in missing]
    for row in completed:
        verdict = evaluate_seed(reward, row["metrics"], row.get("metric_rounding_decimals"))
        row.update(verdict)
    if missing or len(completed) != required:
        status = "incomplete"
    else:
        support = sum(row["status"] == "pass" for row in completed) / required
        bad = sum(row["structural_bad"] for row in completed) / required
        status = ("bad" if bad >= reward["clash_policy"]["single_model"]["bad_when_bad_seed_fraction_at_least"]
                  else "support" if support >= reward["clash_policy"]["single_model"]["support_when_clean_seed_fraction_at_least"]
                  else "uncertain")
    counts = Counter(row["status"] for row in completed)
    failed = Counter(name for row in completed for name in row["failed_rules"])
    return {"model": model, "status": status, "completed_seeds": len(completed),
            "required_seeds": required, "seed_status_counts": dict(counts),
            "seed_failure_counts": dict(failed), "missing_seeds": missing, "seeds": completed}


def evaluate_candidate(reward, candidate_id, models):
    expected = model_names(reward)
    by_model = {row["model"]: row for row in models}
    if set(by_model) != set(expected) or len(by_model) != len(models):
        raise ValueError("Candidate models must match the V5 model contract")
    ordered = [evaluate_model(reward, name, by_model[name].get("seeds", [])) for name in expected]
    incomplete = [row["model"] for row in ordered if row["status"] == "incomplete"]
    support = sum(row["status"] == "support" for row in ordered)
    bad = sum(row["status"] == "bad" for row in ordered)
    if incomplete:
        status = "incomplete"
    elif bad >= 3:
        status = "fail"
    elif support >= 4:
        status = "pass"
    else:
        status = "review"
    all_seeds = [seed for model in ordered for seed in model["seeds"]]
    contacts = [seed["metrics"]["binder_near_hotspot"] for seed in all_seeds
                if type(seed["metrics"].get("binder_near_hotspot")) is bool]
    return {"id": candidate_id, "status": status, "support_models": support, "bad_models": bad,
            "incomplete_models": incomplete, "hotspot_seed_consistency": sum(contacts) / len(contacts) if contacts else None,
            "per_structure_pass_rate": sum(seed["status"] == "pass" for seed in all_seeds) / 25 if len(all_seeds) == 25 else None,
            "models": ordered}


def summarize(reward, candidates):
    counts = Counter(row["status"] for row in candidates)
    structures = [seed for row in candidates for model in row["models"] for seed in model["seeds"]]
    per_model = {}
    for model in model_names(reward):
        rows = [seed for row in candidates for m in row["models"] if m["model"] == model for seed in m["seeds"]]
        failures = Counter(name for seed in rows for name in seed["failed_rules"])
        per_model[model] = {"evaluated_structures": len(rows),
                            "structure_passes": sum(seed["status"] == "pass" for seed in rows),
                            "structure_pass_rate": sum(seed["status"] == "pass" for seed in rows) / len(rows) if rows else None,
                            "model_supports": sum(m["status"] == "support" for row in candidates for m in row["models"] if m["model"] == model),
                            "failed_rule_counts": dict(failures)}
    return {"reward_version": reward["version"], "status": "experimental_shadow_not_production",
            "candidate_count": len(candidates), "verdict_counts": dict(counts),
            "pass_rate": counts["pass"] / len(candidates) if candidates and len(candidates) == counts["pass"] + counts["fail"] + counts["review"] else None,
            "models": per_model, "evaluated_structures": len(structures), "candidates": candidates}
