"""Adapter for the existing pinned science CLI (`src/tools.py`)."""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import sys
from typing import Any, ClassVar
import uuid

from settings import ROOT
from utils import read_json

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
        "description": "Build a structure for a sequence on a seed/candidate backbone with PyRosetta repack.",
        "fields": {"sequence": "VHH sequence", "source": "optional workspace-relative A/B PDB",
                   "seed": "positive integer (default 20260929)"},
    },
    "sample": {
        "description": "Sample sequences on a backbone with the pinned ProteinMPNN model.",
        "fields": {"positions": "comma-separated 1-based positions/ranges or all",
                   "count": "1..64 sequences (default 8)", "temperature": "0..1 (default 0.2)",
                   "seed": "positive integer (default 20260929)",
                   "source": "optional workspace-relative A/B PDB"},
    },
    "predict": {
        "description": "Run a fresh pinned AF3 prediction without applying Reward rules.",
        "fields": {"sequence": "VHH sequence"},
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
}


@dataclass(frozen=True)
class ScienceTool:
    name: str = "builtin-science"
    description: str = "Pinned inspect/number/design/sample/predict/reward/doctor commands."
    timeout: float = 3700.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action not in ACTIONS:
            raise ValueError(f"unknown science action: {request.action}")
        payload = dict(request.payload)
        output = _output_path(context, payload.pop("output", None), request.action)
        arguments = _arguments(request.action, payload)
        argv = [
            sys.executable, str(ROOT / "src/tools.py"),
            "--target", context.campaign.target,
            "--site", context.campaign.site,
            "--workspace", str(context.workspace.root),
            request.action, "--output", output,
            *arguments,
        ]
        command = CommandTool(
            name=self.name,
            description=self.description,
            build_argv=lambda _request, _context: argv,
            timeout=self.timeout,
        )
        raw = command.run(ToolRequest(request.action, {}), context)
        parsed = _parse_last_json(context, raw)
        if raw.status != "completed" or not parsed or parsed.get("status") != "completed":
            error = ((parsed or {}).get("error") or "science command failed")
            outputs = dict(raw.outputs)
            outputs.update({"error": error, "output": output})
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
                        "summary": _summary(request.action, context, output, result)})
        artifacts = list(raw.artifacts)
        output_directory = context.workspace.path(output)
        if output_directory.exists():
            artifacts.append(output_directory.relative_to(context.workspace.root).as_posix())
        return ToolResult(status="completed", outputs=outputs, artifacts=tuple(artifacts))


def science_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(ScienceTool())
    return registry


def _arguments(action: str, payload: dict) -> list[str]:
    allowed = set(ACTIONS[action]["fields"])
    unknown = set(payload) - allowed
    if unknown:
        raise ValueError(f"unknown {action} fields: {sorted(unknown)}")
    if action == "inspect":
        return ["--structure", _string(payload.get("structure"), "structure")]
    if action in ("number", "predict"):
        return ["--sequence", _string(payload.get("sequence"), "sequence")]
    if action == "design":
        arguments = ["--sequence", _string(payload.get("sequence"), "sequence"),
                     "--seed", str(_integer(payload.get("seed", 20260929), "seed"))]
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
        return {"ranking": result.get("ranking"), "elapsed_seconds": result.get("elapsed_seconds")}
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
