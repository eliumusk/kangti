"""ESMFold2 orthogonal structure predictor for candidate complexes.

Pinned ESMFold2-Fast + ESMC-6B weights (local, hf-mirror downloaded), wrapped
by the ESMscore module from assets/sources/easynano (score_only mode: skip
diffusion, confidence straight from the pair representation — the fast triage
path). `lab esmfold2` takes an A/B candidate complex, re-predicts from
sequences, and reports pTM / ipTM / pLDDT / inter-chain PAE as a second
orthogonal opinion next to Chai-1 and the fixed AF3-based evaluator.
Prediction is evidence, not a verdict: it never writes evaluations.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import sys
from typing import Any, ClassVar
import uuid

import step
from runtime import cache_environment
from settings import ROOT, load_config
from utils import write_json

from .base import ToolContext, ToolRequest, ToolResult
from .registry import ToolRegistry


PYTHON = ROOT / "assets/envs/germinal/bin/python"
ESMSCORE_ROOT = ROOT / "assets/sources/easynano"
ESMFOLD2_WEIGHTS = ROOT / "assets/models/esmfold2/ESMFold2-Fast"
ESMC_WEIGHTS = ROOT / "assets/models/esmfold2/ESMC-6B"

ACTIONS: dict[str, dict[str, Any]] = {
    "predict": {
        "description": (
            "Run the pinned ESMFold2-Fast predictor on an A/B candidate complex in "
            "score-only mode (no diffusion): confidence comes straight from the pair "
            "representation, making this the fastest orthogonal second opinion for "
            "triage. Reports pTM, ipTM, pLDDT, inter-chain PAE and interface contacts. "
            "Prediction is evidence, not a verdict."
        ),
        "fields": {
            "structure": "workspace-relative A/B complex PDB",
        },
    },
}


@dataclass(frozen=True)
class EsmFold2Tool:
    name: str = "esmfold2"
    description: str = (
        "Pinned ESMFold2-Fast orthogonal predictor (score-only, fast triage). "
        "Evidence, not a verdict."
    )
    timeout: float = 1800.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action != "predict":
            raise ValueError(f"unknown esmfold2 action: {request.action}")
        payload = dict(request.payload or {})
        structure = payload.get("structure")
        if not isinstance(structure, str) or not structure.strip():
            raise ValueError("esmfold2 predict needs a workspace-relative structure")
        for path in (ESMFOLD2_WEIGHTS, ESMC_WEIGHTS):
            if not path.is_dir():
                raise ValueError(f"ESMFold2 weights missing: {path}")
        source = context.workspace.path(structure.strip())
        if not source.is_file():
            raise ValueError(f"structure is missing: {structure}")

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        relative = Path("artifacts") / "esmfold2" / run_id
        directory = context.workspace.path(relative)
        host = os.environ.get("KANGTI_HOST") or context.workspace.context().get("host")
        config = load_config()
        gpus = list(config.get("gpu_ids") or ())
        if not gpus:
            raise ValueError("This campaign context has no GPUs")

        request_path = directory / "request.json"
        result_path = directory / "result.json"

        def prepare(work: Path) -> None:
            write_json(request_path, {
                "structure": str(source),
                "esmscore_root": str(ESMSCORE_ROOT),
                "esmfold2_weights": str(ESMFOLD2_WEIGHTS),
                "esmc_weights": str(ESMC_WEIGHTS),
            })

        argv = [str(PYTHON), "-c", _PREDICT_PROGRAM,
                str(request_path), str(result_path)]
        record, _ = step.run(
            ROOT, directory, argv,
            environment=lambda uuid_value: _environment(uuid_value),
            timeout=self.timeout, gpus=gpus,
            minimum_free_mb=config["minimum_free_gpu_mb"], host=host, cwd=directory,
            record={"tool": "esmfold2", "structure": structure.strip()},
            prepare=prepare,
        )
        outputs = {"run_id": run_id,
                   "step_record": _relative(context, directory / "step.json")}
        if record.get("status") != "completed" or not result_path.is_file():
            error = "ESMFold2 prediction failed"
            detail = directory / "stderr.log"
            if detail.is_file():
                tail = detail.read_text(encoding="utf-8").strip().splitlines()[-3:]
                error += ": " + " | ".join(tail)
            return _failure(context, directory, error=error, outputs=outputs)
        result = json.loads(result_path.read_text(encoding="utf-8"))
        outputs["summary"] = result.get("summary")
        outputs["prediction"] = result.get("prediction")
        return ToolResult(status="completed", outputs=outputs,
                          artifacts=(_relative(context, directory),))


def esmfold2_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(EsmFold2Tool())
    return registry


def _environment(uuid_value) -> dict[str, str]:
    environment = {
        key: value for key, value in os.environ.items()
        if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV",
                       "CUDA_VISIBLE_DEVICES")
    }
    environment.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "HF_HOME": str(ROOT / "assets/cache/huggingface"),
        "TORCH_HOME": str(ROOT / "assets/cache/torch"),
        "MPLBACKEND": "Agg",
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    cache_environment(environment, ROOT)
    return environment


# Runs under the Germinal interpreter (torch + transformers 5.19 ESMFold2).
_PREDICT_PROGRAM = r'''
import json
import sys
from pathlib import Path

request = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
result_path = Path(sys.argv[2])
sys.path.insert(0, request["esmscore_root"])
from esmscore import ESMScorer  # noqa: E402

import numpy as np
from Bio import PDB
from Bio.Data.PDBData import protein_letters_3to1

structure = PDB.PDBParser(QUIET=True).get_structure("c", request["structure"])
model = structure[0]
chains = {chain.id: chain for chain in model}
if "A" not in chains or "B" not in chains:
    raise ValueError("candidate must contain target chain A and binder chain B")

def chain_sequence(chain):
    return "".join(protein_letters_3to1[r.resname] for r in chain
                   if r.resname in protein_letters_3to1)

target = chain_sequence(chains["A"])
binder = chain_sequence(chains["B"])

scorer = ESMScorer(
    model_path=request["esmfold2_weights"],
    esmc_path=request["esmc_weights"],
    device="cuda:0",
    mode="score_only",
    chain_a_len=len(target),
    chain_b_len=len(binder),
)
result = scorer.score(binder, target)

summary = {}
for key in ("ptm", "iptm", "mean_plddt", "binder_plddt", "inter_chain_pae"):
    if result.get(key) is not None:
        value = float(result[key])
        summary[key] = round(value, 4)
result_path.write_text(json.dumps({
    "summary": summary,
    "sequences": {"target_len": len(target), "binder_len": len(binder)},
}, ensure_ascii=False, indent=1), encoding="utf-8")
'''


def _relative(context: ToolContext, path: Path) -> str:
    return path.relative_to(context.workspace.root).as_posix()


def _failure(context: ToolContext, directory: Path, *, error: str,
             outputs: dict[str, Any]) -> ToolResult:
    value = {"error": error, **outputs}
    write_json(directory / "failure.json", value)
    return ToolResult(status="failed", outputs=value,
                      artifacts=(_relative(context, directory),))
