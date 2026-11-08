"""BoltzGen adapter for generating fresh VHH backbone and pose hypotheses."""
from __future__ import annotations

import csv
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import subprocess
from typing import Any, ClassVar
import uuid

import kernel.step as step
from kernel.process import cache_environment
from kernel.config import ROOT, load_config
from kernel.utils import write_json

from .base import ToolContext, ToolRequest, ToolResult
from .registry import ToolRegistry


PROTOCOL = "nanobody-anything"
VERSION = "0.3.2"
DEFAULT_SCAFFOLD = "7eow"
EXECUTABLE = ROOT / "assets/envs/boltzgen/bin/boltzgen"
BIOLOGY_PYTHON = ROOT / "assets/envs/biology/bin/python"
MODEL_CACHE = ROOT / "assets/models/boltzgen"
SCAFFOLD_DIR = ROOT / "assets/tools/boltzgen/example/nanobody_scaffolds"
SCAFFOLDS = {path.stem: path for path in SCAFFOLD_DIR.glob("*.yaml")}

ACTIONS: dict[str, dict[str, Any]] = {
    "generate": {
        "description": (
            "Generate fresh VHH backbones and target-binding poses with pinned BoltzGen. "
            "The target chain A is fixed; chain B is designed. Outputs include candidate-ready "
            "A/B PDBs, the ranking metrics CSV, and per-design provenance. Generated designs "
            "are hypotheses, not passes: register them with `lab candidate register` and run "
            "the fixed evaluator before drawing conclusions."
        ),
        "fields": {
            "num_designs": "total diffusion designs before filtering, 1..256 (default 16)",
            "budget": "diversity-selected designs to materialize, 1..num_designs (default 8)",
            "scaffold": "optional VHH scaffold stem: " + ", ".join(sorted(SCAFFOLDS)) +
                        f" (default {DEFAULT_SCAFFOLD})",
        },
    },
}


@dataclass(frozen=True)
class BoltzgenTool:
    name: str = "boltzgen"
    description: str = (
        f"Pinned BoltzGen {VERSION} {PROTOCOL} generator for fresh VHH poses. "
        "Generation is not evaluation."
    )
    timeout: float = 7200.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action != "generate":
            raise ValueError(f"unknown boltzgen action: {request.action}")
        settings = _settings(request.payload)
        return self._generate(settings, context)

    def _generate(self, settings: dict[str, Any], context: ToolContext) -> ToolResult:
        config = load_config()
        gpus = list(config.get("gpu_ids") or ())
        if not gpus:
            raise ValueError("This campaign context has no GPUs")

        target = Path(context.workspace.context()["target"]["antigen_structure_path"])
        scaffold = SCAFFOLDS[settings["scaffold"]]
        if not EXECUTABLE.is_file():
            raise ValueError(f"BoltzGen executable is missing: {EXECUTABLE}")
        if not MODEL_CACHE.is_dir():
            raise ValueError(f"BoltzGen model cache is missing: {MODEL_CACHE}")
        if not target.is_file():
            raise ValueError(f"target structure is missing: {target}")
        if not scaffold.is_file():
            raise ValueError(f"scaffold is missing: {scaffold}")

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        relative_directory = Path("artifacts") / "boltzgen" / run_id
        directory = context.workspace.path(relative_directory)
        pipeline = directory / "pipeline"
        spec_path = directory / "design.yaml"
        designs_path = directory / "designs.json"
        host = os.environ.get("KANGTI_HOST") or context.workspace.context().get("host")

        def prepare(path: Path) -> None:
            path.joinpath("designs").mkdir()
            spec_path.write_text(_design_spec(target, scaffold), encoding="utf-8")

        argv = [
            str(EXECUTABLE), "run", str(spec_path),
            "--protocol", PROTOCOL,
            "--output", str(pipeline),
            "--num_designs", str(settings["num_designs"]),
            "--budget", str(settings["budget"]),
            "--devices", "1",
            "--use_kernels", "false",
            "--cache", str(MODEL_CACHE),
        ]
        from .artifact_index import publishing_command
        argv = publishing_command(ROOT, directory, argv,
                                  [f"pipeline/final_ranked_designs/final_{settings['budget']}_designs/*.cif",
                                   f"pipeline/final_ranked_designs/final_designs_metrics_{settings['budget']}.csv"])
        record, _ = step.run(
            ROOT,
            directory,
            argv,
            environment=lambda uuid: _environment(uuid),
            timeout=self.timeout,
            gpus=gpus,
            minimum_free_mb=config["minimum_free_gpu_mb"],
            host=host,
            cwd=directory,
            record={"tool": "boltzgen", "version": VERSION, "protocol": PROTOCOL,
                    "target": context.campaign.target, "scaffold": settings["scaffold"],
                    "num_designs": settings["num_designs"], "budget": settings["budget"]},
            prepare=prepare,
        )
        base_outputs = {
            "run_id": run_id,
            "pipeline": _relative(context, pipeline),
            "design_yaml": _relative(context, spec_path),
            "step_record": _relative(context, directory / "step.json"),
        }
        if record.get("status") != "completed":
            return _failure(
                directory, context,
                error=f"BoltzGen process ended with status {record.get('status')}",
                outputs=base_outputs | {"process": record.get("process")},
            )

        try:
            outputs = _materialize(context, directory, pipeline, target, settings)
        except Exception as exc:
            return _failure(
                directory, context,
                error=f"{type(exc).__name__}: {exc}",
                outputs=base_outputs,
            )

        outputs = base_outputs | outputs
        write_json(designs_path, {"tool": self.name, "version": VERSION,
                                  "protocol": PROTOCOL, **outputs})
        outputs["designs_index"] = _relative(context, designs_path)
        artifacts = (_relative(context, directory),
                     _relative(context, designs_path),
                     _relative(context, directory / "step.json"))
        if outputs.get("metrics_csv"):
            artifacts += (_relative(context, context.workspace.path(outputs["metrics_csv"])),)
        status = "completed"
        return ToolResult(status=status, outputs=outputs, artifacts=artifacts)


def boltzgen_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(BoltzgenTool())
    return registry


def _settings(payload) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    allowed = set(ACTIONS["generate"]["fields"])
    unknown = set(payload) - allowed
    if unknown:
        raise ValueError(f"unknown generate fields: {sorted(unknown)}")
    scaffold = payload.get("scaffold", DEFAULT_SCAFFOLD)
    if not isinstance(scaffold, str) or not scaffold:
        raise ValueError("scaffold must be a non-empty string")
    if scaffold not in SCAFFOLDS:
        raise ValueError(f"unknown scaffold {scaffold!r}; choose from {sorted(SCAFFOLDS)}")
    num_designs = _integer(payload.get("num_designs", 16), "num_designs", 1, 256)
    budget = _integer(payload.get("budget", 8), "budget", 1, num_designs)
    return {"scaffold": scaffold, "num_designs": num_designs, "budget": budget}


def _design_spec(target: Path, scaffold: Path) -> str:
    return (
        "entities:\n"
        "  - file:\n"
        f"      path: {json.dumps(str(target))}\n"
        "      include:\n"
        "        - chain:\n"
        "            id: A\n"
        "  - file:\n"
        "      path:\n"
        f"        - {json.dumps(str(scaffold))}\n"
    )


def _environment(uuid_value) -> dict[str, str]:
    environment = {
        key: value for key, value in os.environ.items()
        if key not in ("PYTHONPATH", "CUDA_VISIBLE_DEVICES", "JAX_PLATFORMS")
    }
    cache_environment(environment, ROOT)
    environment.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "HF_HUB_OFFLINE": "1",
        "TRANSFORMERS_OFFLINE": "1",
        "TOKENIZERS_PARALLELISM": "false",
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    return environment


def _materialize(context: ToolContext, directory: Path, pipeline: Path,
                 target: Path, settings: dict[str, Any]) -> dict[str, Any]:
    ranked = pipeline / "final_ranked_designs"
    metrics = ranked / f"final_designs_metrics_{settings['budget']}.csv"
    designs_dir = ranked / f"final_{settings['budget']}_designs"
    if not metrics.is_file():
        raise ValueError(f"BoltzGen did not write the final metrics CSV: {metrics}")
    if not designs_dir.is_dir():
        raise ValueError(f"BoltzGen did not write final designs: {designs_dir}")
    from .artifact_index import published_files
    cifs = [p for p in published_files(directory, directory / 'artifact-index.json') if p.suffix == '.cif']
    if not cifs:
        raise ValueError("BoltzGen final design directory is empty")

    with metrics.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError("BoltzGen final metrics CSV is empty")

    jobs, rejected = [], []
    for index, row in enumerate(rows, 1):
        cif = _match_cif(row, cifs)
        if cif is None:
            rejected.append({"row": index, "error": "no final CIF matches metrics file_name",
                             "file_name": row.get("file_name")})
            continue
        design_id = str(row.get("id") or cif.stem)
        output = directory / "designs" / f"{index:03d}-{_safe_stem(design_id)}.pdb"
        jobs.append({"design_id": design_id, "row": row, "cif": cif, "pdb": output})

    conversion_request = directory / "conversion-request.json"
    conversion_results = directory / "conversion-results.json"
    write_json(conversion_request, {
        "target": str(target),
        "output": str(conversion_results),
        "designs": [{"cif": str(job["cif"]), "pdb": str(job["pdb"])} for job in jobs],
    })
    _convert(conversion_request, conversion_results, directory)
    converted = json.loads(conversion_results.read_text(encoding="utf-8"))
    if len(converted) != len(jobs):
        raise ValueError("BoltzGen structure conversion did not return one result per design")

    designs = []
    for job, result in zip(jobs, converted):
        if result.get("status") != "completed":
            rejected.append({"id": job["design_id"], "error": result.get("error")})
            continue
        sequences = result.get("chain_sequences") or {}
        if not result.get("target_matches"):
            rejected.append({
                "id": job["design_id"],
                "error": "target chain A does not match the campaign target structure",
            })
            continue
        sequence = str(job["row"].get("designed_chain_sequence") or "").strip().upper()
        if not sequence:
            sequence = str(sequences.get("B") or "")
        if set(sequences) != {"A", "B"} or sequences.get("B") != sequence:
            rejected.append({
                "id": job["design_id"],
                "error": "final structure sequences do not match the metrics CSV",
                "metrics_sequence": sequence,
                "structure_sequences": sequences,
            })
            continue
        designs.append({
            "id": job["design_id"],
            "sequence": sequence,
            "structure_file": _relative(context, job["pdb"]),
            "source_cif": _relative(context, job["cif"]),
            "metrics": _metric_summary(job["row"]),
        })

    return {
        "scaffold": settings["scaffold"],
        "num_designs": settings["num_designs"],
        "budget": settings["budget"],
        "metrics_csv": _relative(context, metrics),
        "final_designs_dir": _relative(context, designs_dir),
        "designs": designs,
        "rejected": rejected,
    }


def _convert(request: Path, results: Path, cwd: Path) -> None:
    program = r'''
import contextlib
import io
import json
import sys

from Bio.Data.PDBData import protein_letters_3to1
from Bio.PDB import PDBParser
from biology.structures import cif_to_pdb, pdb_sequences

with open(sys.argv[1], encoding="utf-8") as stream:
    request = json.load(stream)
target_structure = PDBParser(QUIET=True).get_structure("target", request["target"])
if len(target_structure) != 1:
    raise ValueError("target structure must contain exactly one model")
target_chains = {chain.id: chain for chain in target_structure[0]}
if "A" not in target_chains:
    raise ValueError("target structure has no chain A")
target = "".join(protein_letters_3to1[residue.resname]
                 for residue in target_chains["A"] if residue.resname in protein_letters_3to1)
answers = []
for item in request["designs"]:
    log = io.StringIO()
    try:
        with contextlib.redirect_stdout(log):
            sequences = cif_to_pdb(item["cif"], item["pdb"], drop_zero=True)
        answers.append({
            "status": "completed",
            "chain_sequences": sequences,
            "target_matches": sequences.get("A") == target,
            "conversion_log": log.getvalue(),
        })
    except Exception as exc:
        try:
            from pathlib import Path
            Path(item["pdb"]).unlink(missing_ok=True)
        except OSError:
            pass
        answers.append({
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "conversion_log": log.getvalue(),
        })
with open(request["output"], "w", encoding="utf-8") as stream:
    json.dump(answers, stream, ensure_ascii=False, indent=2)
'''
    environment = os.environ.copy()
    environment.update({"PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1"})
    process = subprocess.run(
        [str(BIOLOGY_PYTHON), "-c", program, str(request)],
        cwd=cwd, env=environment, capture_output=True, text=True, errors="replace", timeout=300,
    )
    (cwd / "conversion.stdout.log").write_text(process.stdout, encoding="utf-8")
    (cwd / "conversion.stderr.log").write_text(process.stderr, encoding="utf-8")
    if process.returncode != 0 or not results.is_file():
        detail = process.stderr.strip() or process.stdout.strip() or "no conversion output"
        raise RuntimeError(f"BoltzGen structure conversion failed: {detail}")


def _match_cif(row, cifs):
    name = Path(str(row.get("file_name") or "")).name
    if not name:
        return None
    exact = [path for path in cifs if path.name == name]
    if len(exact) == 1:
        return exact[0]
    suffixed = [path for path in cifs if path.name.endswith("_" + name)]
    return suffixed[0] if len(suffixed) == 1 else None


def _metric_summary(row: dict[str, str]) -> dict[str, Any]:
    fields = (
        "final_rank", "design_to_target_iptm", "min_design_to_target_pae", "design_ptm",
        "filter_rmsd", "designfolding-filter_rmsd", "plip_hbonds", "plip_saltbridge",
        "delta_sasa_refolded", "design_largest_hydrophobic_patch_refolded",
        "design_chain_hydrophobicity", "design_hydrophobicity", "num_filters_passed",
    )
    values = {key: _scalar(row[key]) for key in fields if key in row}
    values.update({key: _scalar(value) for key, value in row.items()
                   if key.startswith("pass_") and key.endswith("_filter")})
    return values


def _scalar(value):
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    if text.lower() in ("nan", "none", "null", "na"):
        return None
    try:
        return int(text)
    except ValueError:
        try:
            number = float(text)
            return number if math.isfinite(number) else None
        except ValueError:
            return text


def _safe_stem(value: str) -> str:
    return "".join(character if character.isalnum() or character in "._-" else "_"
                   for character in value)[:80] or "design"


def _relative(context: ToolContext, path: Path) -> str:
    return path.relative_to(context.workspace.root).as_posix()


def _failure(directory: Path, context: ToolContext, *, error: str,
             outputs: dict[str, Any]) -> ToolResult:
    value = {"error": error, **outputs}
    write_json(directory / "failure.json", value)
    return ToolResult(status="failed", outputs=value,
                      artifacts=(_relative(context, directory),))


def _integer(value, name: str, minimum: int, maximum: int) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be an integer between {minimum} and {maximum}")
    return value
