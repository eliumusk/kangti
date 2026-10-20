"""Closed-loop candidate search: `python3 -m loop run|metrics`.

Why: the open-ended Codex explorer improvises, and the variance shows (the
same config spreads 5x in fresh passes across runs). This loop replaces
improvisation with an explicit cycle — pool -> policy -> operators ->
structures -> reward -> pool — where the policy is a pure function over
JSON documents that a future LLM/MASS planner can replace. All science still
happens in `tools.py` / `generate.py` subprocesses; this module never
imports biology, and every artifact path stays inside the run directory.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time

from . import metrics as loop_metrics
from .budget import gpu_seconds, make_budget, stop_reason
from .operators import OPERATORS
from .policy import POLICIES
from .pool import Pool, candidate_id, cdr3_of, load_history, rules_passed
from fleet import VERDICT_RANK
from settings import ROOT, load_context
from utils import inside, now, read_json, safe_id, write_json

import run as run_module

TOOLS_CLI = ROOT / "src" / "tools.py"
GENERATE_CLI = ROOT / "src" / "generate.py"
AMINO_ACIDS = set("ACDEFGHIKLMNPQRSTVWY")


def resolve_context(args, p):
    """Context plus deadline, mirroring run.py:resolve_options without a backend check."""
    context = load_context(args.target, ROOT / "runs", args.site)
    context["host"] = socket.gethostname()
    if args.gpus is not None:
        context["gpu_ids"] = list(dict.fromkeys(int(x) for x in args.gpus.split(",") if x.strip()))
    if any(x < 0 for x in context["gpu_ids"]):
        p.error("GPU IDs must be nonnegative")
    context["history_mode"] = args.history
    if args.geometry_workers:
        context["toolbox"]["geometry_workers"] = args.geometry_workers
    if args.hours is not None:
        if not math.isfinite(args.hours * 3600) or args.hours <= 0:
            p.error("--hours must be finite and positive; omit it for no time limit")
        context["deadline_unix"] = time.time() + args.hours * 3600
    return context


def seed_info(context):
    """The seed pose every run starts from; CDR positions come from target.json
    until the authoritative ANARCII numbering of the seed is on disk."""
    target = context["target"]
    return {"sequence": target.get("seed_binder_sequence"), "structure_file": None,
            "cdr_positions": list(target.get("cdr_positions") or []),
            "cdr3_positions": list(target.get("cdr3_positions") or [])}


def wall_remaining(context):
    deadline = context.get("deadline_unix")
    return None if deadline is None else max(0.0, deadline - time.time())


def tool_timeout(context, base):
    remaining = wall_remaining(context)
    budget = base if remaining is None else min(base, remaining)
    return budget + 120


def call_tools(context, work, tool, output_rel, extra, base_timeout):
    """One tools.py call; its marker file makes every call idempotent.

    The marker differs per tool: most tools land `result.json` in the output
    directory itself, but reward keeps each call's result.json inside
    `attempt-NN/` and accumulates `reward-report.json` at the output root.
    An existing output without its marker is a step that died mid-flight;
    step.run refuses existing directories, so the retry lands in a sibling.
    """
    output = inside(work, output_rel)
    marker = output / ("reward-report.json" if tool == "reward" else "result.json")
    if marker.is_file():
        return read_json(marker)
    if output.exists():
        for attempt in range(1, 10):
            if not inside(work, f"{output_rel}-retry{attempt}").exists():
                return call_tools(context, work, tool, f"{output_rel}-retry{attempt}",
                                  extra, base_timeout)
        raise RuntimeError(f"Too many partial outputs for {output_rel}")
    argv = [sys.executable, str(TOOLS_CLI), "--context", str(work / "context.json"),
            tool, "--output", output_rel] + [str(argument) for argument in extra]
    result = subprocess.run(argv, cwd=work, capture_output=True, text=True,
                            timeout=tool_timeout(context, base_timeout))
    if result.returncode != 0 or not marker.is_file():
        tail = "\n".join((result.stdout or "").splitlines()[-5:] + (result.stderr or "").splitlines()[-5:])
        raise RuntimeError(f"tools.py {tool} -> {output_rel} failed (rc={result.returncode}): {tail}")
    return read_json(marker)


def call_generate(context, work, call, output_rel):
    output = inside(work, output_rel)
    marker = output / ".parsed.json"
    if marker.is_file():
        return read_json(marker)
    if output.exists():
        # Same mid-flight death rule as call_tools: retry into a sibling.
        for attempt in range(1, 10):
            if not inside(work, f"{output_rel}-retry{attempt}").exists():
                return call_generate(context, work, call, f"{output_rel}-retry{attempt}")
        raise RuntimeError(f"Too many partial outputs for {output_rel}")
    arguments = call["arguments"]
    argv = [sys.executable, str(GENERATE_CLI), "--tool", arguments["tool"],
            "--workspace", str(work), "--output", output_rel,
            "--gpus", ",".join(str(index) for index in context["gpu_ids"]),
            "--timeout", str(arguments.get("timeout") or 1800)]
    if arguments.get("stage"):
        argv += ["--stage", arguments["stage"]]
    argv += ["--"] + [str(argument) for argument in arguments.get("arguments") or []]
    result = subprocess.run(argv, cwd=work, capture_output=True, text=True,
                            timeout=tool_timeout(context, arguments.get("timeout") or 1800))
    if result.returncode != 0:
        tail = "\n".join((result.stdout or "").splitlines()[-5:] + (result.stderr or "").splitlines()[-5:])
        raise RuntimeError(f"generate.py {arguments['tool']} failed (rc={result.returncode}): {tail}")
    sequences = parse_fasta_sequences(output)
    payload = {"sequences": sequences}
    write_json(marker, payload)
    return payload


def parse_fasta_sequences(directory):
    """Canonical amino-acid strings from every fasta a generator left behind."""
    sequences = []
    for path in sorted(Path(directory).rglob("*")):
        if path.suffix.lower() not in (".fa", ".fasta") or not path.is_file():
            continue
        for line in path.read_text(errors="replace").splitlines():
            line = line.strip()
            if line and not line.startswith(">") and set(line) <= AMINO_ACIDS:
                sequences.append(line)
    return sequences


def execute_call(context, work, action, call, round_no, index):
    root_rel = f"workers/loop/ops/r{round_no:03d}-a{index:02d}-{action['operator']}"
    if call["tool"] == "sample":
        arguments = call["arguments"]
        extra = ["--positions", arguments["positions"], "--count", str(arguments["count"]),
                 "--temperature", str(arguments["temperature"]), "--seed", str(arguments["seed"])]
        if arguments.get("source"):
            extra += ["--source", arguments["source"]]
        return call_tools(context, work, "sample", f"{root_rel}/sample", extra,
                          context["toolbox"]["timeout_seconds"])
    if call["tool"] == "generate":
        return call_generate(context, work, call, root_rel)
    raise ValueError(f"Unknown tool call kind: {call['tool']}")


def execute_actions(actions, view, context, work, pool, round_no):
    """Expand actions into candidate specs; tool calls run in parallel.

    Failures land in the pool as notes (the zero-yield signal), never as a
    crashed round. Pool writes stay on the main thread.
    """
    def run_action(index, action):
        operator = OPERATORS[action["operator"]]
        call = operator["tool_call"](action, view) if operator.get("tool_call") else None
        results = execute_call(context, work, action, call, round_no, index) if call else None
        produced = operator["expand"](action, view, results)
        for spec in produced:
            spec["operator"] = action["operator"]
            spec["parent_id"] = action.get("candidate_id")
        return produced

    specs = []
    with ThreadPoolExecutor(max_workers=min(8, max(1, len(actions)))) as executor:
        futures = {executor.submit(run_action, index, action): (index, action)
                   for index, action in enumerate(actions)}
        for future in as_completed(futures):
            index, action = futures[future]
            try:
                specs += future.result()
            except Exception as exc:
                pool.append({"type": "note", "at": now(),
                             "note": f"action r{round_no}-a{index} ({action['operator']}): "
                                     f"{type(exc).__name__}: {exc}"})
    return specs


def structure_matches(chains, target_sequence_a, sequence):
    """The reward validator's contract: chain A is the antigen, chain B is the candidate."""
    return chains.get("A") == target_sequence_a and chains.get("B") == sequence


def validate_structure(context, work, structure_rel, sequence, cid):
    """One `tools.py inspect` call proving a structure matches its panel entry.

    Historical poses can carry an outdated antigen construct (e.g. a warm-started
    PDB whose chain A predates the current target.json). One such file fails
    validation for its whole reward panel, so no candidate may join a panel
    without this check.
    """
    inspection = call_tools(context, work, "inspect", f"workers/loop/inspect/{cid}",
                            ["--structure", structure_rel], 120)
    if not structure_matches(inspection.get("chain_sequences") or {},
                             context["target"]["chain_sequences"]["A"], sequence):
        raise ValueError(f"structure chain mismatch for {cid} "
                         "(historical pose with an outdated antigen construct?)")


def build_candidate(context, work, parents, spec, round_no, history_sequences):
    """Design (repack) + validate + number one accepted spec, as a pool event.

    Pure with respect to the pool — it reads a parent snapshot and never
    appends — so the caller can run builds in parallel and append the events
    itself, in one place, on one thread.
    """
    sequence = spec["sequence"]
    parent = parents.get(spec.get("parent_id") or "")
    generation = (parent["generation"] + 1) if parent else 1
    cid = candidate_id(spec["operator"], generation, sequence)
    if spec.get("structure_path"):
        # A spec carrying its own verified pose (e.g. a reproduce control with
        # a length-mismatched CDR) stages that file instead of repacking.
        structure_rel = f"workers/loop/design/{cid}/design.pdb"
        destination = inside(work, structure_rel)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(spec["structure_path"], destination)
    else:
        design_rel = f"workers/loop/design/{cid}"
        extra = ["--sequence", sequence, "--seed", str(20261019 + generation)]
        if spec.get("source"):
            extra += ["--source", spec["source"]]
        design = call_tools(context, work, "design", design_rel, extra,
                            context["toolbox"]["timeout_seconds"])
        structure_rel = design["structure_file"]
    validate_structure(context, work, structure_rel, sequence, cid)
    numbering = call_tools(context, work, "number", f"workers/loop/numbering/{cid}",
                           ["--sequence", sequence], 300)
    cdr3_positions = numbering.get("cdr3_positions") or []
    params = dict(spec.get("params") or {})
    params["structure_validated"] = True
    return {"type": "proposed", "round": round_no, "id": cid, "sequence": sequence,
            "structure_file": structure_rel, "parent_id": spec.get("parent_id"),
            "operator": spec["operator"], "generation": generation,
            "params": params, "cdr3": cdr3_of(sequence, cdr3_positions),
            "cdr_positions": numbering.get("cdr_positions") or [], "cdr3_positions": cdr3_positions,
            "novelty": "reused" if sequence in history_sequences else "new"}


def build_round(context, work, pool, specs, round_no, history_sequences, cap):
    """Build the round's candidates in parallel, then append events in order.

    Duplicate sequences inside one batch collapse onto their first event;
    every build failure becomes a pool note instead of killing the round.
    """
    seen, fresh = set(pool.sequences), []
    for spec in specs:
        if spec["sequence"] not in seen:
            seen.add(spec["sequence"])
            fresh.append(spec)
    room = max(0, cap - len(pool.candidates))
    events = []
    with ThreadPoolExecutor(max_workers=min(8, max(1, len(fresh[:room])))) as executor:
        futures = {executor.submit(build_candidate, context, work, dict(pool.candidates),
                                   spec, round_no, history_sequences): spec
                   for spec in fresh[:room]}
        for future in as_completed(futures):
            try:
                events.append(future.result())
            except Exception as exc:
                spec = futures[future]
                pool.append({"type": "note", "at": now(),
                             "note": f"candidate {spec['sequence'][:16]}... ({spec['operator']}): "
                                     f"{type(exc).__name__}: {exc}"})
    for event in sorted(events, key=lambda event: event["id"]):
        pool.append(event)


def slim_checks(checks):
    return {rule: {key: check.get(key) for key in ("value", "status", "op", "threshold")}
            for rule, check in (checks or {}).items()}


def absorb_reports(pool, work, wanted):
    """Move scored rows from finished reward reports into the pool log.

    This is the crash window between `tools.py reward` writing its report
    and the loop recording the verdicts; the report on disk already counts
    (fleet.tally reads it), so the pool must not disagree with it. Two rules
    keep that true: unfinished panels are skipped (their rows are not
    verdicts yet), and a later report may upgrade a verdict by VERDICT_RANK —
    the same best-verdict rule fleet.tally uses when a candidate was
    measured in more than one panel.
    """
    reward_root = work / "workers" / "loop" / "reward"
    for report_path in sorted(reward_root.glob("panel-*/part-*/reward-report.json")):
        try:
            report = read_json(report_path)
        except ValueError:
            continue
        if report.get("measurement_complete") is False:
            continue
        for row in report.get("candidates") or []:
            record = pool.candidates.get(row.get("id"))
            if record is None or row["id"] not in wanted:
                continue
            previous = record["scored"]
            if previous is not None and VERDICT_RANK[row["status"]] <= VERDICT_RANK[previous["status"]]:
                continue
            pool.append({"type": "scored", "id": row["id"], "status": row["status"],
                         "failed_rules": row.get("failed_rules") or [],
                         "not_evaluated_rules": row.get("not_evaluated_rules") or [],
                         "unavailable_rules": row.get("unavailable_rules") or [],
                         "rules_passed": rules_passed(row.get("checks") or {}),
                         "short_circuited": row.get("short_circuited"),
                         "checks": slim_checks(row.get("checks")), "scored_at": now()})


def quarantine_invalid(context, work, pool, pending):
    """Drop candidates whose structure can never pass reward validation.

    Candidates proposed before build-time validation existed (or by a crashed
    older process) are checked once here; a failure becomes an explicit
    incomplete verdict, so one bad file cannot poison every future panel.
    """
    valid = []
    for record in pending:
        if (record.get("params") or {}).get("structure_validated"):
            valid.append(record)
            continue
        cid = record["id"]
        try:
            validate_structure(context, work, record["structure_file"], record["sequence"], cid)
            valid.append(record)
        except Exception as exc:
            pool.append({"type": "note", "at": now(),
                         "note": f"quarantined {cid}: {type(exc).__name__}: {exc}"})
            pool.append({"type": "scored", "id": cid, "status": "incomplete",
                         "failed_rules": [], "not_evaluated_rules": [],
                         "unavailable_rules": [rule["name"] for rule in context["reward"]["rules"]],
                         "rules_passed": 0, "short_circuited": None, "checks": {},
                         "scored_at": now()})
    return valid


def run_reward(context, work, pool, round_no):
    """Score every proposed-but-unscored candidate, resuming unfinished parts.

    Each part gets its own candidates file: parts sharing one file would all
    re-measure the whole panel (that bug once burned 4x the GPU-hours).
    """
    pending = [record for record in pool.unscored() if record["structure_file"]]
    if not pending:
        return
    if not context["gpu_ids"]:
        raise RuntimeError("reward needs GPUs; pass --gpus")
    absorb_reports(pool, work, set(pool.candidates))
    pending = [record for record in pool.unscored() if record["structure_file"]]
    if not pending:
        return
    # Only after absorbing what the panels already know: whatever is still
    # unscored at this point must join a panel, and only valid files may.
    pending = quarantine_invalid(context, work, pool, pending)
    if not pending:
        return
    pending_ids = {record["id"] for record in pending}
    calls, covered = [], set()
    for part in sorted((work / "workers" / "loop" / "reward").glob("panel-*/part-*")):
        report_path = part / "reward-report.json"
        complete = False
        if report_path.is_file():
            try:
                complete = read_json(report_path).get("measurement_complete") is not False
            except ValueError:
                continue
        if complete or (not report_path.is_file() and not (part / "metrics.json").is_file()):
            continue  # finished, or never started
        # An unfinished part resumes with its own panel file; loop-v1-001 era
        # runs shared one panel file across parts, hence the fallback.
        for panel_rel in (f"workers/loop/panels/{part.parent.name}-{part.name}.json",
                          f"workers/loop/panels/{part.parent.name}.json"):
            try:
                entries = read_json(inside(work, panel_rel))
            except ValueError:
                continue
            claim = [entry["id"] for entry in entries
                     if entry["id"] in pending_ids and entry["id"] not in covered]
            if claim:
                calls.append((panel_rel, str(part.relative_to(work))))
                covered |= set(claim)
                break
    fresh = [record for record in pending if record["id"] not in covered]
    if fresh:
        panels_dir = work / "workers" / "loop" / "panels"
        panel_no = len(set(p.name.split("-part-")[0] for p in panels_dir.glob("panel-*.json"))) + 1
        lanes = max(1, len(context["gpu_ids"]))
        chunks = [fresh[index::lanes] for index in range(lanes) if fresh[index::lanes]]
        for index, chunk in enumerate(chunks):
            panel_rel = f"workers/loop/panels/panel-{panel_no:03d}-part-{index}.json"
            write_json(inside(work, panel_rel),
                       [{"id": record["id"], "sequence": record["sequence"],
                         "structure_file": record["structure_file"], "operator": record["operator"]}
                        for record in chunk])
            calls.append((panel_rel, f"workers/loop/reward/panel-{panel_no:03d}/part-{index}"))
    base = context["toolbox"]["timeout_seconds"]
    # Parts run in parallel: each reward call leases its own GPU from
    # context["gpu_ids"] via the NFS flock, so spare GPUs are used and a
    # surplus of parts simply waits for a lease instead of failing.
    with ThreadPoolExecutor(max_workers=max(1, len(calls))) as executor:
        futures = {executor.submit(call_tools, context, work, "reward", output_rel,
                                   ["--candidates", panel_rel], base): output_rel
                   for panel_rel, output_rel in calls}
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as exc:
                pool.append({"type": "note", "at": now(),
                             "note": f"reward part {futures[future]} failed: "
                                     f"{type(exc).__name__}: {exc}"})
    absorb_reports(pool, work, set(pool.candidates))


def number_seed(context, work, pool, seed):
    """Authoritative CDR positions for the seed pose; target.json is the fallback."""
    if not seed.get("sequence"):
        return seed
    try:
        result = call_tools(context, work, "number", "workers/loop/numbering/seed",
                            ["--sequence", seed["sequence"]], 300)
        if result.get("cdr_positions") and result.get("cdr3_positions"):
            return {"sequence": seed["sequence"], "structure_file": None,
                    "cdr_positions": result["cdr_positions"], "cdr3_positions": result["cdr3_positions"]}
    except Exception as exc:
        pool.append({"type": "note", "at": now(),
                     "note": f"seed numbering failed, using target.json positions: {exc}"})
    return seed


def warm_start(context, work, pool, history, count):
    """Seed the pool with historical passers on their own verified poses.

    The seed pose fails Stage I on most sites, so a cold pool has no verified
    pose to resample from. Historical passers bring their own structures
    (copied into this run's workspace, since tool paths must stay inside it)
    and go through this run's reward like everyone else — the exploit route
    gets real parents from round two on, and their re-scores double as
    extra scoring-chain controls. Newest runs win the dedup. Sites without
    any historical passer fall back to their best near-miss poses.
    """
    picked, seen = [], set()
    for entry in reversed(history.get("passing") or []):
        if entry["sequence"] in seen or not entry.get("structure"):
            continue
        seen.add(entry["sequence"])
        picked.append(entry)
        if len(picked) >= count:
            break
    if len(picked) < count:
        # Hard sites have no historical passers at all; their best near-misses
        # still carry verified poses worth exploiting.
        for entry in history.get("near_misses") or []:
            if len(picked) >= count:
                break
            if entry["sequence"] in seen or not entry.get("structure"):
                continue
            seen.add(entry["sequence"])
            picked.append(entry)
    staged = 0
    for entry in picked:
        try:
            cid = candidate_id("warmstart", 0, entry["sequence"])
            relative = f"workers/loop/warmstart/{cid}.pdb"
            destination = inside(work, relative)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(entry["structure"], destination)
            validate_structure(context, work, relative, entry["sequence"], cid)
            numbering = call_tools(context, work, "number", f"workers/loop/numbering/{cid}",
                                   ["--sequence", entry["sequence"]], 300)
            cdr3_positions = numbering.get("cdr3_positions") or []
            pool.append({"type": "proposed", "round": 0, "id": cid, "sequence": entry["sequence"],
                         "structure_file": relative, "parent_id": None, "operator": "warmstart",
                         "generation": 0, "params": {"from_run": entry["run"],
                                                     "structure_validated": True},
                         "cdr3": cdr3_of(entry["sequence"], cdr3_positions),
                         "cdr_positions": numbering.get("cdr_positions") or [],
                         "cdr3_positions": cdr3_positions, "novelty": "reused"})
            staged += 1
        except Exception as exc:
            pool.append({"type": "note", "at": now(),
                         "note": f"warm-start {entry.get('run')}: {type(exc).__name__}: {exc}"})
    pool.append({"type": "note", "at": now(),
                 "note": f"warm-start staged {staged} historical passers"})
    return staged


def quota_from(args):
    quota = {"exploit": args.exploit, "explore": args.explore, "control": args.control}
    if any(value < 0 for value in quota.values()) or not sum(quota.values()):
        raise SystemExit("Quota shares must be nonnegative and not all zero")
    return quota


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return ""


def loop_main(args, context, work):
    site = context["target"]["id"]
    history = load_history(ROOT, site, exclude=work.name)
    pool = Pool(work / "workers" / "loop").rebuild()
    seed = number_seed(context, work, pool, seed_info(context))
    if not (seed.get("sequence") and seed.get("cdr_positions")):
        raise RuntimeError("No seed pose: the target needs a seed sequence with CDR positions")
    if args.warm_start and not pool.candidates:
        warm_start(context, work, pool, history, args.warm_start)
    quota = quota_from(args)
    policy = POLICIES[args.policy]()
    history_sequences = set(history["sequences"])
    status, note = "completed", ""
    for _ in range(args.candidates + 32):
        pool.rebuild()
        budget = make_budget(args.candidates, len(pool.candidates), wall_remaining(context),
                             args.gpu_seconds, gpu_seconds(work), quota)
        reason = stop_reason(budget)
        if reason:
            note = f"stopped: {reason}"
            break
        view = pool.view(history=history, seed=seed, site=site, near_miss_min=policy.near_miss_min)
        actions = policy.plan(view, budget)
        if not actions:
            pool.append({"type": "note", "at": now(), "note": "policy returned an empty plan; pool exhausted"})
            note = "stopped: pool exhausted"
            break
        round_no = max([record["round"] for record in pool.ordered] or [0]) + 1
        specs = execute_actions(actions, view, context, work, pool, round_no)
        build_round(context, work, pool, specs, round_no, history_sequences, args.candidates)
        run_reward(context, work, pool, round_no)
        loop_metrics.write_metrics(work, loop_metrics.compute(work, history))
    else:
        status, note = "incomplete", "stopped: round guard tripped"
    final = loop_metrics.compute(work, history)
    loop_metrics.write_metrics(work, final)
    loop_metrics.write_summary(work, final, site)
    return status, note


def dry_run(args, context, p):
    history = load_history(ROOT, context["target"]["id"])
    pool = Pool(ROOT / "runs" / "loop-dry-run-does-not-create" / "workers" / "loop")
    seed = seed_info(context)
    if not (seed.get("sequence") and seed.get("cdr_positions")):
        p.error("The target needs a seed sequence with CDR positions for the loop to bootstrap")
    quota = quota_from(args)
    policy = POLICIES[args.policy]()
    view = pool.view(history=history, seed=seed, site=context["target"]["id"],
                     near_miss_min=policy.near_miss_min)
    budget = make_budget(args.candidates, 0, args.hours * 3600 if args.hours else None,
                         args.gpu_seconds, 0.0, quota)
    actions = policy.plan(view, budget)
    preview = []
    for action in actions:
        operator = OPERATORS[action["operator"]]
        call = operator["tool_call"](action, view) if operator.get("tool_call") else None
        pure = [] if call else operator["expand"](action, view, None)
        preview.append({"action": action, "describe": operator["describe"](),
                        "tool_call": call, "pure_specs": pure[:3]})
    print(json.dumps({"dry_run": True, "run_name": run_module.next_name(
                          args.target, {"id": context["target"]["id"]}, args.label),
                      "target": args.target, "site": context["target"]["id"],
                      "policy": args.policy, "gpus": context["gpu_ids"],
                      "hours": args.hours, "candidates": args.candidates,
                      "history": {"runs": history["runs"], "sequences": len(history["sequences"]),
                                  "passing": len(history["passing"]), "cdr3s": len(history["cdr3s"])},
                      "quota": quota, "budget": budget, "actions": preview}, ensure_ascii=False, indent=2))
    return 0


def resume_command(args, p):
    """Continue an interrupted loop run from its own directory.

    The pool log, the tool markers and the resumable reward panels make the
    run self-describing; resume only refreshes the deadline and the GPUs.
    """
    work = Path(args.resume).resolve()
    if not (work / "run.json").is_file():
        p.error(f"--resume needs an existing loop run directory: {work}")
    record = read_json(work / "run.json")
    if record.get("backend") != "loop":
        p.error(f"{work.name} is not a loop run")
    if args.hours is None:
        p.error("--resume needs --hours to set a fresh deadline")
    context = read_json(work / "context.json")
    context["host"] = socket.gethostname()
    if args.gpus is not None:
        context["gpu_ids"] = list(dict.fromkeys(int(x) for x in args.gpus.split(",") if x.strip()))
    context["deadline_unix"] = time.time() + args.hours * 3600
    if args.geometry_workers:
        context["toolbox"]["geometry_workers"] = args.geometry_workers
    write_json(work / "context.json", context)
    record.update(status="running", resumed_at=now())
    record.pop("finished_at", None)
    record.pop("note", None)
    write_json(work / "run.json", record)
    print(work, flush=True)
    try:
        status, note = loop_main(args, context, work)
        record.update(status=status)
        if note:
            record["note"] = note
    except KeyboardInterrupt:
        record.update(status="incomplete", note="interrupted")
    except Exception as exc:
        record.update(status="failed", error=f"{type(exc).__name__}: {exc}")
    finally:
        record["finished_at"] = now()
        write_json(work / "run.json", record)
    print(json.dumps({"run": str(work), "status": record["status"]}, ensure_ascii=False))
    return 0 if record["status"] == "completed" else 1


def run_command(args, p):
    if args.resume:
        return resume_command(args, p)
    if not args.target or not args.label:
        p.error("--target and --label are required unless --resume is given")
    context = resolve_context(args, p)
    if args.dry_run:
        return dry_run(args, context, p)
    name = safe_id(run_module.next_name(args.target, {"id": context["target"]["id"]}, args.label))
    work = ROOT / "runs" / name
    while True:
        try:
            work.mkdir(parents=True, exist_ok=False)
            break
        except FileExistsError:
            name = safe_id(run_module.next_name(args.target, {"id": context["target"]["id"]}, args.label))
            work = ROOT / "runs" / name
    context["workspace"] = str(work)
    (work / "workers" / "loop").mkdir(parents=True)
    write_json(work / "context.json", context)
    (work / "README.md").write_text(f"""# {name}

- Target: `{args.target}`, site `{context['target']['id']}`
- Backend: `loop` (closed-loop search; see `workers/loop/pool.jsonl`).
- Read [`summary.md`](summary.md) and [`run.json`](run.json) after completion.
- Reward panels live under [`workers/loop/reward/`](workers/loop/reward/).
""")
    record = {"status": "running", "started_at": now(), "target": args.target,
              "site": context["target"]["id"], "host": context["host"], "label": args.label,
              "workers": 1, "hours": args.hours, "gpus": context["gpu_ids"],
              "commit": git_commit(), "backend": "loop", "sessions": [], "truncated_sessions": [],
              "history_mode": args.history}
    write_json(work / "run.json", record)
    print(work, flush=True)
    try:
        status, note = loop_main(args, context, work)
        record.update(status=status)
        if note:
            record["note"] = note
    except KeyboardInterrupt:
        record.update(status="incomplete", note="interrupted")
    except Exception as exc:
        record.update(status="failed", error=f"{type(exc).__name__}: {exc}")
    finally:
        record["finished_at"] = now()
        write_json(work / "run.json", record)
    print(json.dumps({"run": str(work), "status": record["status"]}, ensure_ascii=False))
    return 0 if record["status"] == "completed" else 1


def metrics_command(args):
    work = Path(args.run).resolve()
    record = read_json(work / "run.json")
    history = load_history(ROOT, record.get("site"), exclude=work.name)
    print(json.dumps(loop_metrics.compute(work, history), ensure_ascii=False, indent=2))
    return 0


def parser():
    p = argparse.ArgumentParser(prog="loop", description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    run_p = commands.add_parser("run", help="One closed-loop search run")
    run_p.add_argument("--target", help="Target directory name; required unless --resume")
    run_p.add_argument("--site", help="Optional target site ID (IL20 has two)")
    run_p.add_argument("--policy", default="near-miss", choices=sorted(POLICIES))
    run_p.add_argument("--hours", type=float, help="Wall-clock cap; omitted means no limit")
    run_p.add_argument("--candidates", type=int, required=True, help="Candidate cap for the whole run")
    run_p.add_argument("--gpus", help="Comma-separated physical GPU IDs; default from config")
    run_p.add_argument("--label", help="Purpose label used in the run name and fleet summaries")
    run_p.add_argument("--resume", type=Path,
                       help="Existing loop run directory to continue; --hours sets a fresh deadline")
    run_p.add_argument("--history", choices=("all", "none"), default="none",
                       help="Recorded on the run; novelty always reads history host-side, read-only")
    run_p.add_argument("--exploit", type=float, default=0.7, help="Quota share for near-miss exploitation")
    run_p.add_argument("--explore", type=float, default=0.2, help="Quota share for novelty exploration")
    run_p.add_argument("--control", type=float, default=0.1, help="Quota share for reproduce controls")
    run_p.add_argument("--gpu-seconds", type=float, default=None, help="Optional GPU-second cap")
    run_p.add_argument("--warm-start", type=int, default=0,
                       help="Stage this many historical passing candidates (with their verified poses) "
                            "into round 0; they are re-scored by this run like any candidate")
    run_p.add_argument("--geometry-workers", type=int, default=4,
                       help="Parallel Stage G (PyRosetta) processes per reward call; 1 keeps the serial path")
    run_p.add_argument("--dry-run", action="store_true",
                       help="Print the first-round plan and budget split; write nothing, touch no GPU")
    metrics_p = commands.add_parser("metrics", help="Recompute loop metrics for one run")
    metrics_p.add_argument("--run", required=True, type=Path, help="Run directory under runs/")
    return p


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    if args.command == "run":
        return run_command(args, p)
    return metrics_command(args)


if __name__ == "__main__":
    raise SystemExit(main())
