"""Optional Mol-1 second opinion for candidate complexes; never a Reward verdict."""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import Any, ClassVar
import uuid

import step
from runtime import cache_environment
from settings import ROOT, load_config, load_context
from utils import read_json, write_json

from .base import ToolContext, ToolRequest, ToolResult
from .registry import ToolRegistry

PYTHON = ROOT / "assets/envs/biology/bin/python"

ACTIONS: dict[str, dict[str, Any]] = {
    "predict": {
        "description": (
            "Re-predict an A/B candidate complex with pinned Mol-1 from its sequences and the "
            "registered target MSA. Return native confidence, ipSAE/pDockQ2 and predicted PDB "
            "as an optional second opinion; this does not write an evaluation or change V4."
        ),
        "fields": {"structure": "workspace-relative complete A/B complex PDB",
                   "seed": "nonnegative prediction seed (default 0)"},
    }
}


@dataclass(frozen=True)
class Mol1Tool:
    name: str = "mol1"
    description: str = "Pinned Mol-1 orthogonal predictor. Optional evidence, not a verdict."
    timeout: float = 1800.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action != "predict":
            raise ValueError(f"unknown mol1 action: {request.action}")
        payload = dict(request.payload or {})
        structure = payload.get("structure")
        if not isinstance(structure, str) or not structure.strip():
            raise ValueError("mol1 predict needs a workspace-relative structure")
        seed = payload.get("seed", 0)
        if type(seed) is not int or seed < 0:
            raise ValueError("seed must be a nonnegative integer")
        source = context.workspace.path(structure.strip())
        if not source.is_file():
            raise ValueError(f"structure is missing: {structure}")
        selected = load_context(context.campaign.target, context.workspace.root,
                                context.campaign.site)
        target = selected["target"]
        protocol = selected["reward"]["measurement_protocol"]
        if not isinstance(protocol.get("target_msa"), dict):
            raise ValueError("Mol-1 second opinion requires the registered target MSA")
        job = {"id": "candidate", "sequence": "",
               "target": {"chain_sequences": target["chain_sequences"]}, "protocol": protocol}

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        directory = context.workspace.path(Path("artifacts") / "mol1" / run_id)
        request_path = directory / "request.json"
        result_path = directory / "result.json"

        def prepare(work: Path) -> None:
            write_json(request_path, {"root": str(ROOT), "structure": str(source), "seed": seed,
                                      "job": job, "ipsae": load_config()["calculator"]["ipsae"]})

        argv = [str(PYTHON), "-c", _PREDICT_PROGRAM, str(request_path), str(result_path)]
        host = os.environ.get("KANGTI_HOST") or context.workspace.context().get("host")
        config = load_config()
        record, _ = step.run(
            ROOT, directory, argv,
            environment=_environment, timeout=self.timeout, gpus=list(config.get("gpu_ids") or ()),
            minimum_free_mb=min(config["minimum_free_gpu_mb"], 8192), host=host, cwd=directory,
            record={"tool": "mol1", "structure": structure.strip(), "seed": seed,
                    "resident_model": "mol1" if "mol1" in os.environ.get("KANGTI_RESIDENT_MODELS", "").split(",") else None,
                    "compute_requires": ["mol1-resident"] if "mol1" in os.environ.get("KANGTI_RESIDENT_MODELS", "").split(",") else ["process"]},
            prepare=prepare,
        )
        outputs = {"run_id": run_id,
                   "step_record": _relative(context, directory / "step.json")}
        if record.get("status") != "completed" or not result_path.is_file():
            error = "Mol-1 prediction failed"
            detail = directory / "stderr.log"
            if detail.is_file():
                error += ": " + " | ".join(detail.read_text().strip().splitlines()[-3:])
            value = {"error": error, **outputs}
            write_json(directory / "failure.json", value)
            return ToolResult(status="failed", outputs=value,
                              artifacts=(_relative(context, directory),))
        result = read_json(result_path)
        outputs.update({"summary": result["summary"], "metrics": result["metrics"],
                        "prediction": result["prediction"], "model": result["model"],
                        "model_version": result["model_version"], "seed": result["seed"]})
        return ToolResult(status="completed", outputs=outputs,
                          artifacts=(_relative(context, directory),))


def mol1_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(Mol1Tool())
    return registry


def _environment(uuid_value) -> dict[str, str]:
    environment = {key: value for key, value in os.environ.items()
                   if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CUDA_VISIBLE_DEVICES")}
    environment.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "", "MOL_ROOT_DIR": str(ROOT / "assets/models/mol1"),
        "PYTHONPATH": str(ROOT / "src"), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
        "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "4", "PYTHONDONTWRITEBYTECODE": "1",
    })
    cache_environment(environment, ROOT)
    environment["TORCH_EXTENSIONS_DIR"] = str(ROOT / "assets/cache/torch/extensions")
    return environment


def _relative(context: ToolContext, path: Path) -> str:
    return path.relative_to(context.workspace.root).as_posix()


_PREDICT_PROGRAM = r'''
import sys
from compute.mol1_resident import predict
predict({"request": sys.argv[1], "result": sys.argv[2]})
'''
