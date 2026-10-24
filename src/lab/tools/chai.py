"""Chai-1 orthogonal structure predictor for candidate complexes.

Pinned chai-lab 0.6.1 (installed in the Germinal env, local weights). `lab chai`
takes an A/B candidate complex, asks Chai-1 to re-predict the structure from
sequences alone, and reports confidence plus interface metrics as an
independent second opinion next to the fixed AF3-based evaluator. Prediction
is evidence, not a verdict: it never writes evaluations or replaces the gate.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
from typing import Any, ClassVar
import uuid

import step
from runtime import cache_environment
from settings import ROOT, load_config
from utils import write_json

from .base import ToolContext, ToolRequest, ToolResult
from .registry import ToolRegistry


PYTHON = ROOT / "assets/envs/germinal/bin/python"
CHAI_DOWNLOADS = ROOT / "assets/models/germinal/chai/downloads"

ACTIONS: dict[str, dict[str, Any]] = {
    "predict": {
        "description": (
            "Run the pinned Chai-1 predictor on an A/B candidate complex: sequences are "
            "re-predicted from scratch and the report carries aggregate score, pLDDT, "
            "inter-chain PAE and interface contacts as an orthogonal second opinion "
            "against the AF3-based evaluator. Prediction is evidence, not a verdict."
        ),
        "fields": {
            "structure": "workspace-relative A/B complex PDB",
            "seed": "prediction seed (default 0)",
        },
    },
}


@dataclass(frozen=True)
class ChaiTool:
    name: str = "chai"
    description: str = "Pinned Chai-1 orthogonal structure predictor. Evidence, not a verdict."
    timeout: float = 1800.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action != "predict":
            raise ValueError(f"unknown chai action: {request.action}")
        payload = dict(request.payload or {})
        structure = payload.get("structure")
        if not isinstance(structure, str) or not structure.strip():
            raise ValueError("chai predict needs a workspace-relative structure")
        seed = payload.get("seed", 0)
        if type(seed) is not int or seed < 0:
            raise ValueError("seed must be a nonnegative integer")
        source = context.workspace.path(structure.strip())
        if not source.is_file():
            raise ValueError(f"structure is missing: {structure}")

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        relative = Path("artifacts") / "chai" / run_id
        directory = context.workspace.path(relative)
        host = os.environ.get("KANGTI_HOST") or context.workspace.context().get("host")
        config = load_config()
        gpus = list(config.get("gpu_ids") or ())
        if not gpus:
            raise ValueError("This campaign context has no GPUs")

        request_path = directory / "request.json"
        result_path = directory / "result.json"

        def prepare(work: Path) -> None:
            write_json(request_path, {"structure": str(source), "seed": seed})

        argv = [str(PYTHON), "-c", _PREDICT_PROGRAM, str(request_path), str(result_path)]
        record, _ = step.run(
            ROOT, directory, argv,
            environment=lambda uuid_value: _environment(uuid_value),
            timeout=self.timeout, gpus=gpus,
            minimum_free_mb=config["minimum_free_gpu_mb"], host=host, cwd=directory,
            record={"tool": "chai", "structure": structure.strip(), "seed": seed},
            prepare=prepare,
        )
        outputs = {"run_id": run_id,
                   "step_record": _relative(context, directory / "step.json")}
        if record.get("status") != "completed" or not result_path.is_file():
            error = "Chai-1 prediction failed"
            detail = (directory / "stderr.log")
            if detail.is_file():
                tail = detail.read_text(encoding="utf-8").strip().splitlines()[-3:]
                error += ": " + " | ".join(tail)
            return _failure(context, directory, error=error, outputs=outputs)
        result = json.loads(result_path.read_text(encoding="utf-8"))
        outputs["summary"] = result.get("summary")
        outputs["prediction"] = result.get("prediction")
        return ToolResult(status="completed", outputs=outputs,
                          artifacts=(_relative(context, directory),))


def chai_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(ChaiTool())
    return registry


def _environment(uuid_value) -> dict[str, str]:
    environment = {
        key: value for key, value in os.environ.items()
        if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV",
                       "CUDA_VISIBLE_DEVICES")
    }
    environment.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "CHAI_DOWNLOADS_DIR": str(CHAI_DOWNLOADS),
        "HF_HOME": str(ROOT / "assets/cache/huggingface"),
        "TORCH_HOME": str(ROOT / "assets/cache/torch"),
        "MPLBACKEND": "Agg",
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    cache_environment(environment, ROOT)
    return environment


# Runs under the Germinal interpreter (chai-lab + Bio + numpy + torch).
_PREDICT_PROGRAM = r'''
import json
import sys
from pathlib import Path

import numpy as np
from Bio import PDB
from Bio.Data.PDBData import protein_letters_3to1
from chai_lab.chai1 import run_inference

request = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
result_path = Path(sys.argv[2])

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

import tempfile
with tempfile.TemporaryDirectory() as tmp:
    fasta = Path(tmp) / "candidate.fasta"
    fasta.write_text(f">protein|name=target\n{target}\n>protein|name=binder\n{binder}\n",
                     encoding="utf-8")
    output_dir = Path(tmp) / "outputs"
    output_dir.mkdir()
    candidates = run_inference(
        fasta_file=fasta,
        output_dir=output_dir,
        num_trunk_recycles=3,
        num_diffn_timesteps=200,
        device="cuda:0",
        use_esm_embeddings=True,
        seed=request.get("seed", 0),
    )
    agg_scores = [rd.aggregate_score.item() for rd in candidates.ranking_data]
    best = int(np.argmax(agg_scores))
    plddt = candidates.plddt[best]
    pae = candidates.pae[best]
    target_len = len(target)
    summary = {
        "aggregate_score": round(float(agg_scores[best]), 4),
        "mean_plddt": round(float(plddt.mean()), 4),
        "binder_plddt": round(float(plddt[target_len:].mean()), 4),
        "target_plddt": round(float(plddt[:target_len].mean()), 4),
        "mean_pae": round(float(pae.mean()), 4),
        "inter_chain_pae": round(float(pae[target_len:, :target_len].mean()), 4),
        "intra_binder_pae": round(float(pae[target_len:, target_len:].mean()), 4),
    }
    # interface contacts in the predicted structure (FASTA order: target, binder)
    cif_path = candidates.cif_paths[best]
    parsed = PDB.MMCIFParser(QUIET=True).get_structure("p", str(cif_path))
    coords = {}
    for chain in parsed[0]:
        coords[chain.id] = np.array([a.get_coord() for a in chain.get_atoms()])
    ids = sorted(coords)
    if len(ids) >= 2:
        distance = np.linalg.norm(coords[ids[0]][:, None, :] - coords[ids[1]][None, :, :],
                                  axis=-1)
        summary["min_inter_chain_distance"] = round(float(distance.min()), 2)
        summary["inter_chain_contacts_4a"] = int((distance < 4.0).sum())
    # save the predicted complex PDB
    out_pdb = result_path.parent / "prediction.pdb"
    writer = PDB.PDBIO()
    writer.set_structure(parsed)
    writer.save(str(out_pdb))
    result_path.write_text(json.dumps({
        "summary": summary,
        "prediction": str(out_pdb.name),
        "sequences": {"target_len": target_len, "binder_len": len(binder)},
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
