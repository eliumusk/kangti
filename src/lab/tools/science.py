"""Atomic science tools, one per pinned `src/tools.py` command.

Every command is an independent tool with its own name, so the journal records
flat tool names (`design`, `sample`, ...) instead of a bundled pseudo-tool.
The shared body only knows how to translate one payload into one `src/tools.py`
subprocess call and read its result back.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import sys
from typing import Any
import uuid

from kernel.config import ROOT

from .base import ToolContext, ToolRequest, ToolResult
from .command import CommandTool
from .registry import ToolRegistry


ACTIONS: dict[str, dict[str, Any]] = {
    "inspect": {
        "description": "Read chain sequences from a workspace-relative PDB.",
        "fields": {"structure": "workspace-relative PDB path"},
    },
    "number": {
        "description": "Run the pinned ANARCII numbering check on a VHH sequence.",
        "fields": {"sequence": "VHH amino-acid sequence"},
    },
    "design": {
        "description": "Build structure(s) for sequence(s) on a backbone with PyRosetta repack.",
        "fields": {"sequence": "single VHH sequence; exactly one of sequence/input",
                   "input": "JSON array file of {sequence, seed?, source?} for batch design; "
                            "exactly one of sequence/input",
                   "source": "optional workspace-relative A/B PDB used as the backbone "
                             "(per-item source overrides it in batch mode)",
                   "seed": "positive integer (default 20260929; per-item seeds override it "
                           "in batch mode)"},
    },
    "sample": {
        "description": "Sample sequences on a backbone with the pinned ProteinMPNN model.",
        "fields": {"positions": "comma-separated 1-based positions/ranges or all",
                   "count": "1..64 sequences (default 8)", "temperature": "0..1 (default 0.2)",
                   "seed": "positive integer (default 20260929)",
                   "source": "optional workspace-relative A/B PDB"},
    },
    "predict": {
        "description": "Run fresh pinned AF3 prediction for one or more sequences without Reward rules.",
        "fields": {"sequence": "VHH amino-acid sequence; repeat for batch prediction"},
    },
    "reward": {
        "description": "Run the fixed AF3 + Rosetta Reward protocol on a candidate JSON file.",
        "fields": {"candidates": "workspace-relative JSON array (id, sequence, structure_file)",
                   "output": "optional existing reward output directory to resume"},
    },
    "doctor": {
        "description": "Check the pinned numbering, AF3, CUDA and Reward environment.",
        "fields": {},
    },
    "perturb": {
        "description": "Rigid-body pose variants (twist/tilt) of a parent A/B complex; "
                       "sequences are untouched and worth is decided by the evaluator.",
        "fields": {"source": "workspace-relative A/B complex PDB",
                   "count": "1..256 variants (default 16)",
                   "mode": "twist (around the approach axis) or tilt (approach direction)",
                   "angle_max": "rotation magnitude in degrees, (0, 180] (default 30)"},
    },
}


@dataclass(frozen=True)
class ScienceAtom:
    """One pinned science command exposed as a single flat tool."""

    name: str
    description: str
    timeout: float = 3700.0

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        return _run_science(self.name, request.payload, context)


def science_registry() -> ToolRegistry:
    registry = ToolRegistry()
    for name, spec in ACTIONS.items():
        registry.register(ScienceAtom(name=name, description=spec["description"]))
    return registry


def _run_science(action: str, payload, context: ToolContext) -> ToolResult:
    from kernel.utils import write_json
    write_json(context.workspace.root / "inputs/science-context.json", context.workspace.context())
    payload = dict(payload or {})
    output = _output_path(context, payload.pop("output", None), action)
    arguments = _arguments(action, payload)
    argv = [
        sys.executable, str(ROOT / "src/tools.py"),
        "--context", str(context.workspace.root / "inputs/science-context.json"),
        action, "--output", output,
        *arguments,
    ]
    command = CommandTool(
        name=action,
        description=ACTIONS[action]["description"],
        build_argv=lambda _request, _context: argv,
        timeout=3700.0,
    )
    raw = command.run(ToolRequest(action, {}), context)
    parsed = _parse_last_json(context, raw)
    if raw.status != "completed" or not parsed or parsed.get("status") != "completed":
        error = ((parsed or {}).get("error") or "science command failed")
        outputs = dict(raw.outputs)
        outputs.update({"error": error, "error_type": (parsed or {}).get("error_type"), "output": output})
        return ToolResult(status="failed", outputs=outputs, artifacts=raw.artifacts)

    result = parsed.get("result")
    if not isinstance(result, dict):
        raise ValueError("science command returned no result object")
    result_path = _find_result(context.workspace.path(output))
    if not result_path.is_file():
        raise ValueError(f"science command did not write a result under {output}")
    result_relative = result_path.relative_to(context.workspace.root).as_posix()
    outputs = dict(raw.outputs)
    outputs.update({"output": output, "result_path": result_relative,
                    "summary": _summary(action, context, output, result)})
    artifacts = list(raw.artifacts)
    output_directory = context.workspace.path(output)
    if output_directory.exists():
        artifacts.append(output_directory.relative_to(context.workspace.root).as_posix())
    return ToolResult(status="completed", outputs=outputs, artifacts=tuple(artifacts))


def _arguments(action: str, payload: dict) -> list[str]:
    allowed = set(ACTIONS[action]["fields"])
    unknown = set(payload) - allowed
    if unknown:
        raise ValueError(f"unknown {action} fields: {sorted(unknown)}")
    if action == "inspect":
        return ["--structure", _string(payload.get("structure"), "structure")]
    if action == "number":
        return ["--sequence", _string(payload.get("sequence"), "sequence")]
    if action == "predict":
        sequences = payload.get("sequence")
        if isinstance(sequences, list):
            if not sequences:
                raise ValueError("sequence must be a non-empty list")
            return [argument for sequence in sequences
                    for argument in ("--sequence", _string(sequence, "sequence"))]
        return ["--sequence", _string(sequences, "sequence")]
    if action == "design":
        if (payload.get("sequence") is None) == (payload.get("input") is None):
            raise ValueError("design requires exactly one of sequence or input")
        if payload.get("sequence") is not None:
            arguments = ["--sequence", _string(payload.get("sequence"), "sequence")]
        else:
            arguments = ["--input", _string(payload.get("input"), "input")]
        arguments += ["--seed", str(_integer(payload.get("seed", 20260929), "seed"))]
        if payload.get("source") is not None:
            arguments += ["--source", _string(payload.get("source"), "source")]
        return arguments
    if action == "sample":
        arguments = ["--positions", _string(payload.get("positions", "all"), "positions"),
                     "--count", str(_integer(payload.get("count", 8), "count")),
                     "--temperature", str(_number(payload.get("temperature", 0.2), "temperature")),
                     "--seed", str(_integer(payload.get("seed", 20260929), "seed"))]
        if payload.get("source") is not None:
            arguments += ["--source", _string(payload.get("source"), "source")]
        return arguments
    if action == "reward":
        return ["--candidates", _string(payload.get("candidates"), "candidates")]
    if action == "perturb":
        return ["--source", _string(payload.get("source"), "source"),
                "--count", str(_integer(payload.get("count", 16), "count")),
                "--mode", _string(payload.get("mode", "twist"), "mode"),
                "--angle-max", str(_number(payload.get("angle_max", 30.0), "angle_max"))]
    return []


def _output_path(context: ToolContext, value, action: str) -> str:
    relative = value or f"artifacts/science/{action}-{uuid.uuid4().hex[:12]}"
    if not isinstance(relative, str) or not relative.strip():
        raise ValueError("output must be a non-empty workspace-relative path")
    resolved = context.workspace.path(relative.strip())
    return resolved.relative_to(context.workspace.root).as_posix()


def _parse_last_json(context: ToolContext, result: ToolResult):
    stdout_path = result.outputs.get("stdout_path")
    if not isinstance(stdout_path, str):
        return None
    path = context.workspace.path(stdout_path)
    if not path.is_file():
        return None
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    try:
        return json.loads(lines[-1]) if lines else None
    except ValueError:
        return None


def _find_result(directory: Path) -> Path:
    direct = directory / "result.json"
    if direct.is_file():
        return direct
    attempts = sorted(directory.glob("attempt-*/result.json"))
    return attempts[-1] if attempts else direct


def _summary(action: str, context: ToolContext, output: str, result: dict) -> dict:
    if action == "inspect":
        return {"chain_sequences": result.get("chain_sequences") or {}}
    if action == "sample":
        sequences_path = context.workspace.path(output) / "sequences.json"
        return {"sequence_count": len(result.get("samples") or ()),
                "unique_sequences": result.get("unique_sequences"),
                "source_sha256": result.get("source_sha256"),
                "sequences_path": sequences_path.relative_to(
                    context.workspace.root).as_posix()}
    if action == "design":
        designs = result.get("designs")
        if designs is not None:
            return {"design_count": len(designs),
                    "structure_files": [item.get("structure_file") for item in designs]}
        return {"structure_file": result.get("structure_file"),
                "sequence": result.get("sequence"),
                "mutation_count": len(result.get("mutations") or ()),
                "local_rosetta_energy": result.get("local_rosetta_energy"),
                "independent_reward": result.get("independent_reward")}
    if action == "reward":
        return {key: result.get(key) for key in (
            "passed_count", "submitted_count", "expected_count", "complete_batch",
            "failed_rule_counts", "pending_candidates")}
    if action == "predict":
        if result.get("predictions") is not None:
            return {"predictions": result["predictions"],
                    "elapsed_seconds": result.get("elapsed_seconds")}
        return {"ranking": result.get("ranking"), "metrics": result.get("metrics"),
                "elapsed_seconds": result.get("elapsed_seconds")}
    if action == "perturb":
        variants = result.get("variants") or []
        return {"variant_count": len(variants),
                "mode": result.get("mode"),
                "binder_ca_rmsd": [item.get("binder_ca_rmsd") for item in variants],
                "structure_files": [item.get("structure_file") for item in variants]}
    return {key: result.get(key) for key in ("status", "reward_version") if key in result}


def _string(value, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value.strip()


def _integer(value, name: str) -> int:
    if type(value) is not int:
        raise ValueError(f"{name} must be an integer")
    return value


def _number(value, name: str) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a number")
    return float(value)
