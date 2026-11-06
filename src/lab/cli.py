"""Thin CLI around the lab facade."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
import json
from pathlib import Path
import sys

from settings import load_config

from .audit import audit as audit_campaign
from .audit import peers as peers_view
from .audit import portfolio as portfolio_view
from .priors import prior_card, render_card
from .verify import verify_candidate
from .domain import (EVALUATION_COMPLETED, EVALUATION_FAILED, EVALUATION_REQUESTED,
                      EXPERIMENT_ABANDONED, EXPERIMENT_COMPLETED, EXPERIMENT_RUNNING)
from .evaluation import EvaluationService
from .lab import Lab
from .reward_evaluator import RewardEvaluator, _shards
from .tools import (ToolService, bindcraft2_registry, boltzgen_registry,
                    chai_registry, esmfold2_registry, germinal_registry,
                    iggm_registry, mol1_registry, rfantibody_registry, science_registry)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="lab", description=__doc__)
    p.add_argument("--root", type=Path, default=Path("."), help="Campaign workspace root")
    commands = p.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="Initialize a clean campaign workspace")
    init.add_argument("--target", required=True)
    init.add_argument("--site", required=True)
    init.add_argument("--metadata", default="{}", help="JSON object")
    init.add_argument("--context", default="{}", help="JSON object")
    init.add_argument("--kind", choices=("experiment", "test"), default="experiment",
                      help="Experiments enter history; tests stay isolated")

    commands.add_parser("status", help="Show the replayed campaign summary")

    experiments = commands.add_parser("experiment", help="Experiment records")
    exp_commands = experiments.add_subparsers(dest="experiment_command", required=True)
    exp_start = exp_commands.add_parser("start")
    exp_start.add_argument("--hypothesis", required=True)
    exp_start.add_argument("--tag", action="append", default=[])
    exp_close = exp_commands.add_parser("close")
    exp_close.add_argument("--id", required=True)
    exp_close.add_argument("--conclusion", required=True)
    exp_close.add_argument("--abandoned", action="store_true")
    exp_show = exp_commands.add_parser("show")
    exp_show.add_argument("--id", required=True)
    exp_list = exp_commands.add_parser("list")
    exp_list.add_argument("--status", choices=(EXPERIMENT_RUNNING, EXPERIMENT_COMPLETED,
                                               EXPERIMENT_ABANDONED))

    candidates = commands.add_parser("candidate", help="Candidate records")
    cand_commands = candidates.add_subparsers(dest="candidate_command", required=True)
    cand_register = cand_commands.add_parser("register")
    cand_register.add_argument("--experiment", required=True)
    cand_register.add_argument("--input", required=True, help="JSON array file, or - for stdin")
    cand_list = cand_commands.add_parser("list")
    cand_list.add_argument("--experiment")

    evaluations = commands.add_parser("evaluation", help="Evaluation records")
    eval_commands = evaluations.add_subparsers(dest="evaluation_command", required=True)
    eval_request = eval_commands.add_parser("request")
    eval_request.add_argument("--experiment", required=True)
    eval_request.add_argument("--candidate", action="append", required=True)
    eval_request.add_argument("--protocol")
    eval_complete = eval_commands.add_parser("complete")
    eval_complete.add_argument("--id", required=True)
    eval_complete.add_argument("--status", choices=("completed", "failed"), required=True)
    eval_complete.add_argument("--verdict")
    eval_complete.add_argument("--failed-rule", action="append", default=[])
    eval_complete.add_argument("--checks", default="{}")
    eval_complete.add_argument("--artifacts", default="{}")
    eval_list = eval_commands.add_parser("list")
    eval_list.add_argument("--experiment")
    eval_list.add_argument("--candidate")
    eval_list.add_argument("--status", choices=(EVALUATION_REQUESTED, EVALUATION_COMPLETED,
                                                EVALUATION_FAILED))
    eval_run = eval_commands.add_parser("run")
    eval_run.add_argument("--experiment", required=True)
    eval_run.add_argument("--candidate", action="append", required=True)
    eval_run.add_argument("--reevaluate", action="store_true",
                          help="create new requests instead of reusing completed/pending evaluations")

    observation = commands.add_parser("observation", help="Agent observations")
    obs_commands = observation.add_subparsers(dest="observation_command", required=True)
    obs_add = obs_commands.add_parser("add")
    obs_add.add_argument("--experiment", required=True)
    obs_add.add_argument("--text", required=True)
    obs_add.add_argument("--evidence", action="append", default=[])

    # --- flat science commands: one verb, one atomic tool --------------------
    inspect = commands.add_parser("inspect", help="Read chain sequences from a PDB")
    inspect.add_argument("--structure", required=True, help="workspace-relative PDB path")
    inspect.add_argument("--experiment")

    number = commands.add_parser("number", help="ANARCII numbering check on a VHH sequence")
    number.add_argument("--sequence", required=True)
    number.add_argument("--experiment")

    design = commands.add_parser(
        "design", help="Build structure(s) for sequence(s) with PyRosetta repack")
    design.add_argument("--sequence", help="single VHH sequence; exactly one of --sequence/--input")
    design.add_argument("--input",
                        help="JSON array file of {sequence, seed?, source?} for batch design")
    design.add_argument("--source",
                        help="workspace-relative A/B PDB backbone; defaults to target seed")
    design.add_argument("--seed", type=int, default=20260929)
    design.add_argument("--experiment")

    sample = commands.add_parser(
        "sample", help="Sample sequences on a backbone with pinned ProteinMPNN")
    sample.add_argument("--positions", default="all", help="1-based positions/ranges, or all")
    sample.add_argument("--count", type=int, default=8)
    sample.add_argument("--temperature", type=float, default=0.2)
    sample.add_argument("--seed", type=int, default=20260929)
    sample.add_argument("--source",
                        help="workspace-relative A/B PDB backbone; defaults to target seed")
    sample.add_argument("--experiment")

    predict = commands.add_parser(
        "predict", help="Fresh pinned AF3 prediction without reward rules")
    predict.add_argument("--sequence", action="append", required=True,
                         help="VHH sequence; repeat for batch prediction")
    predict.add_argument("--experiment")

    reward = commands.add_parser(
        "reward", help="Fixed AF3 + Rosetta reward protocol on a candidates JSON file")
    reward.add_argument("--candidates", required=True,
                        help="workspace-relative JSON array (id, sequence, structure_file)")
    reward.add_argument("--output", help="existing reward output directory to resume")
    reward.add_argument("--experiment")

    perturb = commands.add_parser(
        "perturb", help="Rigid-body pose variants (twist/tilt) of a parent A/B complex")
    perturb.add_argument("--source", required=True,
                         help="workspace-relative A/B complex PDB")
    perturb.add_argument("--count", type=int, default=16)
    perturb.add_argument("--mode", choices=("twist", "tilt"), default="twist")
    perturb.add_argument("--angle-max", type=float, default=30.0,
                         help="rotation magnitude in degrees")
    perturb.add_argument("--experiment")

    doctor = commands.add_parser("doctor", help="Check the pinned science environment")
    doctor.add_argument("--experiment")

    boltzgen = commands.add_parser(
        "boltzgen", help="Pinned BoltzGen fresh VHH pose generator (generation is not evaluation)")
    boltzgen.add_argument("--num-designs", type=int, default=16,
                          help="total diffusion designs before filtering, 1..256")
    boltzgen.add_argument("--budget", type=int, default=8,
                          help="diversity-selected designs to materialize, 1..num-designs")
    boltzgen.add_argument("--scaffold", default="7eow")
    boltzgen.add_argument("--experiment")

    rfantibody = commands.add_parser(
        "rfantibody", help="Pinned RFantibody three-stage VHH generator (generation is not evaluation)")
    rfantibody.add_argument("--num-designs", type=int, default=16,
                            help="backbones before filtering, 1..128")
    rfantibody.add_argument("--seqs-per-struct", type=int, default=4,
                            help="ProteinMPNN sequences per backbone, 1..8")
    rfantibody.add_argument("--loops", default="H1:7,H2:6,H3:5-13", help="CDR length spec")
    rfantibody.add_argument("--experiment")

    iggm = commands.add_parser(
        "iggm", help="Pinned IgGM CDR co-design generator (generation is not evaluation)")
    iggm.add_argument("--num-samples", type=int, default=8,
                      help="designs per call, 1..32")
    iggm.add_argument("--temperature", type=float, default=1.0,
                      help="sampling temperature, 0.1..1.5")
    iggm.add_argument("--region", choices=("cdr3", "cdr-all"), default="cdr3",
                      help="CDR region to redesign")
    iggm.add_argument("--experiment")

    germinal = commands.add_parser(
        "germinal", help="Pinned Germinal iterative VHH designer (generation is not evaluation)")
    germinal.add_argument("--trajectories", type=int, default=8,
                          help="hallucination attempts, 1..64")
    germinal.add_argument("--passing-designs", type=int, default=2,
                          help="stop after this many accepted designs")
    germinal.add_argument("--experiment")

    chai = commands.add_parser(
        "chai", help="Pinned Chai-1 orthogonal structure predictor (evidence, not a verdict)")
    chai.add_argument("--structure", required=True,
                      help="workspace-relative A/B complex PDB")
    chai.add_argument("--seed", type=int, default=0)
    chai.add_argument("--experiment")
    mol1 = commands.add_parser(
        "mol1", help="Pinned Mol-1 orthogonal structure predictor (evidence, not a verdict)")
    mol1.add_argument("--structure", required=True,
                      help="workspace-relative complete A/B complex PDB")
    mol1.add_argument("--seed", type=int, default=0)
    mol1.add_argument("--experiment")
    esmfold2 = commands.add_parser(
        "esmfold2",
        help="Pinned ESMFold2-Fast orthogonal predictor, score-only fast triage "
             "(evidence, not a verdict)")
    esmfold2.add_argument("--structure", required=True,
                          help="workspace-relative A/B complex PDB")
    esmfold2.add_argument("--experiment")
    bindcraft2 = commands.add_parser(
        "bindcraft2",
        help="Pinned BindCraft2 gradient-based VHH designer, forced targeting "
             "(hypotheses, not passes; zero accepted is a legitimate result)")
    bindcraft2.add_argument("--final-designs", type=int, default=2)
    bindcraft2.add_argument("--max-trajectories", type=int, default=40)
    bindcraft2.add_argument("--hotspots",
                            help="comma-separated target residues (default: target spec)")
    bindcraft2.add_argument("--experiment")

    audit_cmd = commands.add_parser(
        "audit", help="Read-only audit projection: freshness, diversity, polish")
    audit_cmd.add_argument("--also", action="append", type=Path, default=[],
                           help="additional campaign roots to include")
    audit_cmd.add_argument("--history-root", action="append", type=Path, default=[],
                           help="directory holding historical runs (default: repo runs/, "
                                "except cold-start campaigns)")
    audit_cmd.add_argument("--portfolio", action="store_true",
                           help="aggregate all listed roots as one flock (coverage, "
                                "shared basins, unique value)")

    peers_cmd = commands.add_parser(
        "peers", help="Cross-campaign claims and conclusions (read-only)")
    peers_cmd.add_argument("--also", action="append", type=Path, default=[],
                           help="additional campaign roots to include")

    priors_cmd = commands.add_parser(
        "priors", help="Target prior card: what worked and what died (read-only)")
    priors_cmd.add_argument("--target", required=True,
                            help="target name (e.g. rfk)")
    priors_cmd.add_argument("--history-root", action="append", type=Path, default=[],
                            help="directory holding historical runs (default: repo runs/)")
    priors_cmd.add_argument("--render", action="store_true",
                            help="markdown rendering instead of JSON")

    verify_cmd = commands.add_parser(
        "verify", help="Read-only binding-evidence second opinion (not a gate)")
    verify_cmd.add_argument("--candidate", required=True,
                            help="registered candidate id with a completed evaluation")
    return p


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "init":
            lab = Lab.initialize(args.root, args.target, args.site,
                                 metadata=_json_object(args.metadata, "metadata"),
                                 context=_json_object(args.context, "context"),
                                 kind=args.kind)
            _print({"root": str(lab.workspace.root), "campaign": asdict(lab.campaign)})
            return 0
        if args.command == "audit":
            roots = [args.root, *args.also]
            if args.portfolio:
                _print(portfolio_view(roots, history_roots=args.history_root or None))
                return 0
            _print([audit_campaign(root, history_roots=args.history_root or None,
                                   current_roots=roots) for root in roots])
            return 0
        if args.command == "peers":
            _print(peers_view([args.root, *args.also]))
            return 0
        if args.command == "priors":
            card = prior_card(args.target, history_roots=args.history_root or None)
            if args.render:
                print(render_card(card))
            else:
                _print(card)
            return 0
        if args.command == "verify":
            _print(verify_candidate(args.root, args.candidate))
            return 0
        lab = Lab.open(args.root)
        if args.command == "status":
            _print(lab.status())
            return 0
        if args.command == "experiment":
            return _experiment(lab, args)
        if args.command == "candidate":
            return _candidate(lab, args)
        if args.command == "evaluation":
            return _evaluation(lab, args)
        if args.command == "observation":
            return _observation(lab, args)
        if args.command in SCIENCE_ATOMS:
            return _atom(lab, args)
        if args.command == "boltzgen":
            return _boltzgen(lab, args)
        if args.command == "rfantibody":
            return _rfantibody(lab, args)
        if args.command == "iggm":
            return _iggm(lab, args)
        if args.command == "germinal":
            return _germinal(lab, args)
        if args.command == "chai":
            return _chai(lab, args)
        if args.command == "mol1":
            return _mol1(lab, args)
        if args.command == "esmfold2":
            return _esmfold2(lab, args)
        if args.command == "bindcraft2":
            return _bindcraft2(lab, args)
        raise ValueError(f"unknown command: {args.command}")
    except Exception as exc:
        print(json.dumps({"status": "error", "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False), file=sys.stderr)
        return 1


def _experiment(lab: Lab, args) -> int:
    action = args.experiment_command
    if action == "start":
        _print(asdict(lab.start_experiment(args.hypothesis, tags=args.tag)))
    elif action == "close":
        _print(asdict(lab.close_experiment(args.id, args.conclusion,
                                           abandoned=args.abandoned)))
    elif action == "show":
        detail = lab.memory.experiment_detail(args.id)
        _print({"root": str(lab.workspace.root), **detail})
    elif action == "list":
        _print([asdict(item) for item in lab.memory.experiments_for(args.status)])
    else:
        raise ValueError(action)
    return 0


def _candidate(lab: Lab, args) -> int:
    action = args.candidate_command
    if action == "register":
        payload = json.loads(sys.stdin.read()) if args.input == "-" else json.loads(
            Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            raise ValueError("candidate input must be a JSON array")
        _print([asdict(item) for item in lab.register_candidates(args.experiment, payload)])
    elif action == "list":
        _print([asdict(item) for item in lab.memory.candidates_for(args.experiment)])
    else:
        raise ValueError(action)
    return 0


def _evaluation(lab: Lab, args) -> int:
    action = args.evaluation_command
    if action == "request":
        _print([asdict(item) for item in lab.request_evaluations(
            args.experiment, args.candidate, protocol=args.protocol)])
    elif action == "complete":
        _print(asdict(lab.complete_evaluation(
            args.id, status=args.status, verdict=args.verdict,
            failed_rules=args.failed_rule,
            checks=_json_object(args.checks, "checks"),
            artifacts=_json_object(args.artifacts, "artifacts"))))
    elif action == "list":
        _print([asdict(item) for item in lab.memory.evaluations_for(
            experiment_id=args.experiment, candidate_id=args.candidate,
            status=args.status)])
    elif action == "run":
        gpu_count = len(load_config().get("gpu_ids") or ())
        service = EvaluationService(
            lab, RewardEvaluator(
                lab, ToolService(lab, science_registry()),
                max_parallel=max(1, gpu_count)))
        _print([asdict(item) for item in service.evaluate(
            args.experiment, args.candidate, force=args.reevaluate)])
    else:
        raise ValueError(action)
    return 0


def _observation(lab: Lab, args) -> int:
    if args.observation_command != "add":
        raise ValueError(args.observation_command)
    _print(asdict(lab.record_observation(args.experiment, args.text, evidence=args.evidence)))
    return 0


SCIENCE_ATOMS = ("inspect", "number", "design", "sample", "predict", "reward", "doctor",
                 "perturb")


def _prediction_rows(lab: Lab, run) -> list[dict]:
    sequences = run.request["sequence"]
    sequences = [sequences] if isinstance(sequences, str) else sequences
    if run.status != "completed":
        return [{"sequence": sequence, "status": "failed", "tool_run_id": run.id,
                 "error": run.error or run.outputs.get("error")}
                for sequence in sequences]
    result_path = run.outputs["result_path"]
    result = json.loads(lab.workspace.path(result_path).read_text(encoding="utf-8"))
    predictions = result.get("predictions") or [result]
    rows = []
    for prediction in predictions:
        artifacts = {}
        for key, value in prediction["artifacts"].items():
            path = Path(value)
            if path.is_absolute():
                path = path.relative_to(lab.workspace.root)
            artifacts[key] = path.as_posix()
        rows.append({"sequence": prediction["sequence"], "status": "completed",
                     "metrics": prediction["metrics"], "artifacts": artifacts,
                     "ranking": prediction["ranking"], "result_path": result_path,
                     "tool_run_id": run.id})
    return rows


def _predict(lab: Lab, args) -> int:
    sequences = list(args.sequence)
    gpu_count = len(load_config().get("gpu_ids") or ())
    shard_count = min(len(sequences), max(1, gpu_count))
    service = ToolService(lab, science_registry())
    with ThreadPoolExecutor(max_workers=shard_count, thread_name_prefix="predict") as executor:
        runs = list(executor.map(
            lambda shard: service.run("predict", "predict", {"sequence": shard},
                                      experiment_id=args.experiment),
            _shards(sequences, shard_count)))
    _print([row for run in runs for row in _prediction_rows(lab, run)])
    return 0 if all(run.status == "completed" for run in runs) else 1


def _atom(lab: Lab, args) -> int:
    """Run one flat science command through the tool service.

    The journal records the tool under its own flat name; `experiment_id` is
    optional provenance for `experiment show`.
    """
    name = args.command
    if name == "predict" and len(args.sequence) > 1:
        return _predict(lab, args)
    payload = {}
    if name == "inspect":
        payload = {"structure": args.structure}
    elif name == "number":
        payload = {"sequence": args.sequence}
    elif name == "design":
        if (args.sequence is None) == (args.input is None):
            raise ValueError("design requires exactly one of --sequence or --input")
        payload = {"seed": args.seed}
        if args.sequence is not None:
            payload["sequence"] = args.sequence
        else:
            payload["input"] = args.input
        if args.source is not None:
            payload["source"] = args.source
    elif name == "sample":
        payload = {"positions": args.positions, "count": args.count,
                   "temperature": args.temperature, "seed": args.seed}
        if args.source is not None:
            payload["source"] = args.source
    elif name == "predict":
        payload = {"sequence": args.sequence[0]}
    elif name == "reward":
        payload = {"candidates": args.candidates}
        if args.output is not None:
            payload["output"] = args.output
    elif name == "perturb":
        payload = {"source": args.source, "count": args.count, "mode": args.mode,
                   "angle_max": args.angle_max}
    run = ToolService(lab, science_registry()).run(
        name, name, payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _boltzgen(lab: Lab, args) -> int:
    payload = {"num_designs": args.num_designs, "budget": args.budget,
               "scaffold": args.scaffold}
    run = ToolService(lab, boltzgen_registry()).run(
        "boltzgen", "generate", payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _rfantibody(lab: Lab, args) -> int:
    payload = {"num_designs": args.num_designs, "seqs_per_struct": args.seqs_per_struct,
               "loops": args.loops}
    run = ToolService(lab, rfantibody_registry()).run(
        "rfantibody", "generate", payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _iggm(lab: Lab, args) -> int:
    payload = {"num_samples": args.num_samples, "temperature": args.temperature,
               "region": args.region}
    run = ToolService(lab, iggm_registry()).run(
        "iggm", "generate", payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _germinal(lab: Lab, args) -> int:
    payload = {"max_trajectories": args.trajectories,
               "max_passing_designs": args.passing_designs}
    run = ToolService(lab, germinal_registry()).run(
        "germinal", "generate", payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _chai(lab: Lab, args) -> int:
    payload = {"structure": args.structure, "seed": args.seed}
    run = ToolService(lab, chai_registry()).run(
        "chai", "predict", payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _mol1(lab: Lab, args) -> int:
    payload = {"structure": args.structure, "seed": args.seed}
    run = ToolService(lab, mol1_registry()).run(
        "mol1", "predict", payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _esmfold2(lab: Lab, args) -> int:
    payload = {"structure": args.structure}
    run = ToolService(lab, esmfold2_registry()).run(
        "esmfold2", "predict", payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _bindcraft2(lab: Lab, args) -> int:
    payload = {"final_designs": args.final_designs,
               "max_trajectories": args.max_trajectories}
    if args.hotspots:
        payload["hotspots"] = args.hotspots
    run = ToolService(lab, bindcraft2_registry()).run(
        "bindcraft2", "design", payload, experiment_id=args.experiment)
    _print(asdict(run))
    return 0 if run.status == "completed" else 1


def _json_object(text: str, name: str) -> dict:
    try:
        value = json.loads(text)
    except ValueError as exc:
        raise ValueError(f"{name} must be valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a JSON object")
    return value


def _print(value) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))
