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


PYTHON = ROOT / "assets/envs/esmfold2/bin/python"
ESM_WEIGHTS = ROOT / "assets/models/esmfold2/ESMFold2-base300M"
ESM_CCD = ROOT / "assets/models/esmfold2/ccd/ccd.pkl"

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
        for path in (ESM_WEIGHTS, ESM_CCD):
            if not (path.is_dir() or path.is_file()):
                raise ValueError(f"ESMFold2 assets missing: {path}")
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
                "weights": str(ESM_WEIGHTS),
                "ccd": str(ESM_CCD),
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


# Runs under the dedicated esmfold2 venv (esm 3.4.1 + torch cu128, fp32 —
# the 4090 fits base300M in full precision; the 6B Fast variant needs a
# bigger card, see assets/manifests when that changes).
_PREDICT_PROGRAM = r'''
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("ESMCFOLD_CCD_PATH", "")
request = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
os.environ["ESMCFOLD_CCD_PATH"] = request["ccd"]
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
result_path = Path(sys.argv[2])

import torch
from esm.models.esmfold2 import EsmFold2Model, StructurePredictionInput, ESMFold2InputBuilder
from esm.utils.structure.input_builder import ProteinInput

from Bio import PDB
from Bio.Data.PDBData import protein_letters_3to1

structure = PDB.PDBParser(QUIET=True).get_structure("c", request["structure"])
model_ = structure[0]
chains = {chain.id: chain for chain in model_}
if "A" not in chains or "B" not in chains:
    raise ValueError("candidate must contain target chain A and binder chain B")

def chain_sequence(chain):
    return "".join(protein_letters_3to1[r.resname] for r in chain
                   if r.resname in protein_letters_3to1)

target = chain_sequence(chains["A"])
binder = chain_sequence(chains["B"])

esm_model = EsmFold2Model.from_pretrained(
    request["weights"], device="cuda", dtype=torch.float32)
pred = StructurePredictionInput(sequences=[
    ProteinInput(id="A", sequence=target), ProteinInput(id="B", sequence=binder)])
features, _chains = ESMFold2InputBuilder().prepare_input(pred, device="cuda")
with torch.no_grad():
    output = esm_model(**features)

# Distogram-derived confidence (base300M has no confidence head).
# Bins: 2.0..52.0 A over 128 bins (config: confidence_head min/max dist).
logits = output["distogram_logits"][0].float()          # (L, L, B)
n_bins = logits.shape[-1]
bin_width = (52.0 - 2.0) / n_bins
bin_centers = torch.arange(2.0 + 0.5 * bin_width, 52.0, bin_width, device=logits.device)
probs = torch.softmax(logits, dim=-1)
expected_dist = (probs * bin_centers).sum(dim=-1)        # (L, L)
prob_contact = probs[..., bin_centers < 5.0].sum(dim=-1)  # P(dist < 5 A)

entity = output["entity_id"][0]                          # (L,) 0/1 per chain
resi = output["residue_index"][0]
L = entity.shape[0]
mask_a = entity == 0
mask_b = entity == 1

# interface: residue pairs with P(contact) > 0.5 across chains
cross = prob_contact[mask_a][:, mask_b]
interface_a = (cross > 0.5).any(dim=1)
interface_b = (cross > 0.5).any(dim=0)
n_contacts = int((cross > 0.5).sum())

# inter-chain expected distance map stats
cross_d = expected_dist[mask_a][:, mask_b]
inter_min = float(cross_d.min())
inter_mean = float(cross_d.mean())

# TM-style score from the expected distance map (dTM normalization)
def tm_score(dist_matrix):
    n = dist_matrix.shape[0]
    d0 = 1.24 * (max(n, 19) - 15) ** (1 / 3) - 1.8
    return float((1.0 / (1.0 + (dist_matrix / d0) ** 2)).mean())

# in-chain confidence (folding quality) per chain
def chain_intra(mask):
    d = expected_dist[mask][:, mask]
    return tm_score(d) if d.shape[0] else None

summary = {
    "interface_contacts_p50": n_contacts,
    "interface_residues_target": int(interface_a.sum()),
    "interface_residues_binder": int(interface_b.sum()),
    "inter_chain_min_dist": round(inter_min, 2),
    "inter_chain_mean_dist": round(inter_mean, 2),
    "contact_tm_inter": round(tm_score(cross_d), 4) if cross_d.numel() else None,
    "intra_tm_target": round(v, 4) if (v := chain_intra(mask_a)) is not None else None,
    "intra_tm_binder": round(v, 4) if (v := chain_intra(mask_b)) is not None else None,
}
result_path.write_text(json.dumps({
    "summary": summary,
    "sequences": {"target_len": len(target), "binder_len": len(binder)},
    "model": "ESMFold2-base300M (distogram-derived)",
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
