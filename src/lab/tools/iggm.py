"""IgGM adapter: antigen-conditioned VHH CDR co-design (structure + sequence).

Pinned source at assets/sources/iggm (upstream TencentAI4S/IgGM, v1.5
checkpoints). One call builds the design FASTA from the campaign target spec
(seed binder with the chosen CDR region masked as X, fixed antigen sequence),
runs the pinned interpreter on one leased GPU, and materializes candidate-ready
A/B complexes. IgGM resolves weights from os.getcwd()/checkpoints, so the run
directory gets a symlink to the pinned checkpoints. Generation is a hypothesis:
candidates must still be registered and pass the fixed evaluator.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import subprocess
from typing import Any, ClassVar
import uuid

import step
from runtime import cache_environment
from settings import ROOT, load_config
from utils import write_json

from .base import ToolContext, ToolRequest, ToolResult
from .registry import ToolRegistry


PYTHON = ROOT / "assets/envs/iggm/bin/python"
DESIGN = ROOT / "assets/sources/iggm/design.py"
CHECKPOINTS = ROOT / "assets/models/iggm/checkpoints"

ACTIONS: dict[str, dict[str, Any]] = {
    "generate": {
        "description": (
            "Run the pinned IgGM CDR co-design on the campaign target: the seed binder "
            "sequence is masked over the requested CDR region and redesigned (structure "
            "and sequence together) against the fixed antigen. Designs are hypotheses, "
            "not passes: register them and run the fixed evaluator."
        ),
        "fields": {
            "num_samples": "designs per call, 1..32 (default 8)",
            "temperature": "sampling temperature, 0.1..1.5 (default 1.0)",
            "region": "CDR region to redesign: cdr3 or cdr-all (default cdr3)",
        },
    },
}


@dataclass(frozen=True)
class IggmTool:
    name: str = "iggm"
    description: str = "Pinned IgGM CDR co-design generator. Generation is not evaluation."
    timeout: float = 7200.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action != "generate":
            raise ValueError(f"unknown iggm action: {request.action}")
        settings = _settings(request.payload)
        return self._generate(settings, context)

    def _generate(self, settings: dict[str, Any], context: ToolContext) -> ToolResult:
        config = load_config()
        gpus = list(config.get("gpu_ids") or ())
        if not gpus:
            raise ValueError("This campaign context has no GPUs")
        spec = _site_spec(context)
        target_pdb = ROOT / "targets" / context.campaign.target / "target.pdb"
        for path in (PYTHON, DESIGN, CHECKPOINTS, target_pdb):
            if not path.exists():
                raise ValueError(f"IgGM component is missing: {path}")

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        relative = Path("artifacts") / "iggm" / run_id
        directory = context.workspace.path(relative)
        output = directory / "output"
        fasta = directory / "design.fasta"
        host = os.environ.get("KANGTI_HOST") or context.workspace.context().get("host")

        def prepare(work: Path) -> None:
            work.joinpath("checkpoints").symlink_to(CHECKPOINTS,
                                                    target_is_directory=True)
            fasta.write_text(_fasta(spec, settings["region"]), encoding="utf-8")

        hotspots = spec.get("hotspots") or []
        if not hotspots:
            raise ValueError(f"target {context.campaign.target} has no hotspots for IgGM")
        argv = [
            str(PYTHON), str(DESIGN),
            "--fasta", str(fasta),
            "--antigen", str(target_pdb),
            "--epitope", *[str(int(position)) for position in hotspots],
            "--output", str(output),
            "--num_samples", str(settings["num_samples"]),
            "--temperature", str(settings["temperature"]),
        ]
        record, _ = step.run(
            ROOT, directory, argv,
            environment=lambda uuid_value: _environment(uuid_value),
            timeout=self.timeout, gpus=gpus,
            minimum_free_mb=config["minimum_free_gpu_mb"], host=host, cwd=directory,
            record={"tool": "iggm", "target": context.campaign.target,
                    "hotspots": hotspots, **settings},
            prepare=prepare,
        )
        base_outputs = {"run_id": run_id,
                        "step_record": _relative(context, directory / "step.json")}
        if record.get("status") != "completed":
            return _failure(context, directory,
                            error=f"IgGM ended with status {record.get('status')}",
                            outputs=base_outputs | {"process": record.get("process")})
        try:
            outputs = _materialize(context, directory, output, spec)
        except Exception as exc:
            return _failure(context, directory,
                            error=f"{type(exc).__name__}: {exc}", outputs=base_outputs)
        outputs = base_outputs | outputs
        write_json(directory / "designs.json", {"tool": self.name, **outputs})
        outputs["designs_index"] = _relative(context, directory / "designs.json")
        status = "completed" if outputs["designs"] else "failed"
        if status == "failed":
            outputs["error"] = "IgGM produced no candidate-ready designs"
        return ToolResult(status=status, outputs=outputs,
                          artifacts=(_relative(context, directory),))


def iggm_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(IggmTool())
    return registry


def _site_spec(context: ToolContext) -> dict:
    spec_path = ROOT / "targets" / context.campaign.target / "target.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    site = next((item for item in spec["targets"]
                 if item["id"] == context.campaign.site), None)
    if site is None:
        raise ValueError(f"unknown site {context.campaign.site}")
    return site


def _fasta(spec: dict, region: str) -> str:
    binder = spec["seed_binder_sequence"]
    positions = (spec.get("cdr3_positions") if region == "cdr3"
                 else spec.get("cdr_positions")) or []
    if not positions:
        raise ValueError(f"target spec has no CDR positions for region {region}")
    masked = list(binder)
    for position in positions:
        masked[position - 1] = "X"
    antigen = spec["chain_sequences"]["A"]
    return (">H\n" + "".join(masked) + "\n" + ">A\n" + antigen + "\n")


def _settings(payload) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    allowed = set(ACTIONS["generate"]["fields"])
    unknown = set(payload) - allowed
    if unknown:
        raise ValueError(f"unknown generate fields: {sorted(unknown)}")
    num_samples = payload.get("num_samples", 8)
    temperature = payload.get("temperature", 1.0)
    region = payload.get("region", "cdr3")
    if type(num_samples) is not int or not 1 <= num_samples <= 32:
        raise ValueError("num_samples must be an integer between 1 and 32")
    if type(temperature) not in (int, float) or not 0.1 <= temperature <= 1.5:
        raise ValueError("temperature must be between 0.1 and 1.5")
    if region not in ("cdr3", "cdr-all"):
        raise ValueError("region must be cdr3 or cdr-all")
    return {"num_samples": num_samples, "temperature": float(temperature),
            "region": region}


def _environment(uuid_value) -> dict[str, str]:
    environment = {
        key: value for key, value in os.environ.items()
        if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV",
                       "CUDA_VISIBLE_DEVICES", "JAX_PLATFORMS")
    }
    environment.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1",
        "TOKENIZERS_PARALLELISM": "false",
        "HF_HOME": str(ROOT / "assets/cache/huggingface"),
        "TORCH_HOME": str(ROOT / "assets/cache/torch"),
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    cache_environment(environment, ROOT)
    return environment


def _materialize(context: ToolContext, directory: Path, output: Path,
                 spec: dict) -> dict[str, Any]:
    pdbs = sorted(output.glob("*.pdb"))
    if not pdbs:
        raise ValueError(f"IgGM output directory is empty: {output}")
    request = directory / "conversion-request.json"
    results = directory / "conversion-results.json"
    write_json(request, {
        "target_sequence": spec["chain_sequences"]["A"],
        "output": str(results),
        "designs": [{"pdb": str(path)} for path in pdbs],
    })
    process = subprocess.run(
        [str(ROOT / "assets/envs/biology/bin/python"), "-c", _CONVERT_PROGRAM,
         str(request)],
        cwd=directory, env=os.environ | {"PYTHONPATH": str(ROOT / "src"),
                                         "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True, text=True, errors="replace", timeout=600,
    )
    (directory / "conversion.stdout.log").write_text(process.stdout, encoding="utf-8")
    (directory / "conversion.stderr.log").write_text(process.stderr, encoding="utf-8")
    if process.returncode != 0 or not results.is_file():
        detail = process.stderr.strip() or process.stdout.strip() or "no output"
        raise RuntimeError(f"IgGM structure conversion failed: {detail}")
    converted = json.loads(results.read_text(encoding="utf-8"))
    if len(converted) != len(pdbs):
        raise ValueError("conversion did not return one result per design")
    designs, rejected = [], []
    for source, outcome in zip(pdbs, converted):
        if outcome.get("status") != "completed":
            rejected.append({"id": source.stem, "error": outcome.get("error")})
            continue
        designs.append({
            "id": source.stem,
            "sequence": outcome["sequence"],
            "structure_file": _relative(context, Path(outcome["output"])),
            "source_pdb": _relative(context, source),
        })
    return {"designs": designs, "rejected": rejected,
            "output_dir": _relative(context, output)}


# Runs under the biology interpreter. IgGM output uses chain H for the designed
# binder and chain A for the antigen, and systematically omits backbone
# carbonyl O atoms; rewrite to the campaign A/B convention with consecutive
# renumbering, rebuild missing O atoms geometrically (pure bookkeeping: the
# fixed evaluator re-folds from sequence anyway) and verify both sequences.
_CONVERT_PROGRAM = r'''
import json
import math
import sys
from pathlib import Path

import numpy as np
from Bio.Data.PDBData import protein_letters_3to1
from Bio.PDB import PDBIO, PDBParser
from Bio.PDB.Structure import Structure
from Bio.PDB.Model import Model
from Bio.PDB.Chain import Chain
from Bio.PDB.Atom import Atom

O_BOND = 1.231


def vector(atom):
    return np.array(atom.get_coord(), dtype=float)


def rebuild_oxygen(residue, reference):
    """Place a missing carbonyl O anti to the CA/N bisector around C."""
    carbon, alpha = residue["C"], residue["CA"]
    direction = vector(alpha) - vector(carbon)
    if reference is not None:
        direction = direction + (vector(reference) - vector(carbon))
    norm = float(np.linalg.norm(direction))
    if norm < 1e-6:
        direction = vector(alpha) - vector(carbon)
        norm = float(np.linalg.norm(direction))
    position = vector(carbon) + O_BOND * direction / norm
    residue.add(Atom("O", position, 0.0, 1.0, " ", " O  ",
                     len(list(residue)) + 1, "O"))


request = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
target_sequence = request["target_sequence"]
answers = []
for item in request["designs"]:
    try:
        source = PDBParser(QUIET=True).get_structure("d", item["pdb"])
        chains = {chain.id: chain for chain in source[0]}
        if "H" not in chains or "A" not in chains:
            raise ValueError("design must contain designed chain H and antigen chain A")
        binder, antigen_chain = chains["H"], chains["A"]
        antigen = "".join(protein_letters_3to1[r.resname] for r in antigen_chain
                          if r.resname in protein_letters_3to1)
        if antigen != target_sequence:
            raise ValueError("design antigen chain does not match the campaign target")
        rebuilt = 0
        structure = Structure("design")
        model = Model(0)
        for source_chain, chain_id in ((antigen_chain, "A"), (binder, "B")):
            chain = Chain(chain_id)
            residues = [r for r in source_chain if r.resname in protein_letters_3to1]
            for index, residue in enumerate(residues, 1):
                residue.detach_parent()
                residue.id = (" ", index, " ")
                chain.add(residue)
                if "O" not in residue:
                    following = residues[index] if index < len(residues) else None
                    rebuild_oxygen(residue, following["N"] if following
                                   and "N" in following else None)
                    rebuilt += 1
            model.add(chain)
        structure.add(model)
        output = Path(item["pdb"]).with_name(Path(item["pdb"]).stem + "-ab.pdb")
        writer = PDBIO()
        writer.set_structure(structure)
        writer.save(str(output))
        sequence = "".join(protein_letters_3to1[r.resname] for r in binder
                           if r.resname in protein_letters_3to1)
        answers.append({"status": "completed", "output": str(output),
                        "sequence": sequence,
                        "rebuilt_oxygens": rebuilt})
    except Exception as exc:
        answers.append({"status": "failed", "error": f"{type(exc).__name__}: {exc}"})
Path(request["output"]).write_text(json.dumps(answers, indent=1), encoding="utf-8")
'''


def _relative(context: ToolContext, path: Path) -> str:
    return path.relative_to(context.workspace.root).as_posix()


def _failure(context: ToolContext, directory: Path, *, error: str,
             outputs: dict[str, Any]) -> ToolResult:
    value = {"error": error, **outputs}
    write_json(directory / "failure.json", value)
    return ToolResult(status="failed", outputs=value,
                      artifacts=(_relative(context, directory),))
