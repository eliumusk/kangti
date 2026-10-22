"""Thin CLI around the lab facade."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

from settings import load_config

from .domain import (EVALUATION_COMPLETED, EVALUATION_FAILED, EVALUATION_REQUESTED,
                     EXPERIMENT_ABANDONED, EXPERIMENT_COMPLETED, EXPERIMENT_RUNNING)
from .evaluation import EvaluationService
from .lab import Lab
from .reward_evaluator import RewardEvaluator
from .tools import ToolService, lab_registry, science_registry


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="lab", description=__doc__)
    p.add_argument("--root", type=Path, default=Path("."), help="Campaign workspace root")
    commands = p.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="Initialize a clean campaign workspace")
    init.add_argument("--target", required=True)
    init.add_argument("--site", required=True)
    init.add_argument("--metadata", default="{}", help="JSON object")
    init.add_argument("--context", default="{}", help="JSON object")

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

    tool = commands.add_parser("tool", help="Pluggable science tools")
    tool_commands = tool.add_subparsers(dest="tool_command", required=True)
    tool_commands.add_parser("list")
    tool_describe = tool_commands.add_parser("describe")
    tool_describe.add_argument("--name", default="builtin-science")
    tool_run = tool_commands.add_parser("run")
    tool_run.add_argument("--name", default="builtin-science")
    tool_run.add_argument("--action", required=True)
    tool_run.add_argument("--experiment")
    tool_run.add_argument("--input", required=True, help="JSON payload file, or - for stdin")

    observation = commands.add_parser("observation", help="Agent observations")
    obs_commands = observation.add_subparsers(dest="observation_command", required=True)
    obs_add = obs_commands.add_parser("add")
    obs_add.add_argument("--experiment", required=True)
    obs_add.add_argument("--text", required=True)
    obs_add.add_argument("--evidence", action="append", default=[])
    return p


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "init":
            lab = Lab.initialize(args.root, args.target, args.site,
                                 metadata=_json_object(args.metadata, "metadata"),
                                 context=_json_object(args.context, "context"))
            _print({"root": str(lab.workspace.root), "campaign": asdict(lab.campaign)})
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
        if args.command == "tool":
            return _tool(lab, args)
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


def _tool(lab: Lab, args) -> int:
    registry = lab_registry()
    if args.tool_command == "list":
        _print(registry.describe())
        return 0
    if args.tool_command == "describe":
        registry.get(args.name)
        _print(next(item for item in registry.describe() if item["name"] == args.name))
        return 0
    if args.tool_command == "run":
        payload = _json_input(args.input, "payload")
        run = ToolService(lab, registry).run(
            args.name, args.action, payload, experiment_id=args.experiment)
        _print(asdict(run))
        return 0 if run.status == "completed" else 1
    raise ValueError(args.tool_command)


def _json_object(text: str, name: str) -> dict:
    try:
        value = json.loads(text)
    except ValueError as exc:
        raise ValueError(f"{name} must be valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a JSON object")
    return value


def _json_input(value: str, name: str) -> dict:
    text = sys.stdin.read() if value == "-" else Path(value).read_text(encoding="utf-8")
    return _json_object(text, name)


def _print(value) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))
