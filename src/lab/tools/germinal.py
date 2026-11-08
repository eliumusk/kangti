"""Germinal adapter: iterative VHH design via AF2 hallucination + AbLang + AbMPNN.

Pinned source at assets/sources/germinal (Nature Biotech 2026; kangti's 15-rule
reward thresholds are pinned from its filter config). One `run` call executes
the full pipeline on one leased GPU: gradient hallucination through a Chai-1
structure model (local weights), AbLang-guided sequence optimization, AbMPNN
redesign, then its own filter chain. Generation is a hypothesis: candidates
must still be registered and pass the fixed evaluator.

Outputs land in `accepted/` (passed Germinal's own filters) and
`redesign_candidates/` (near-misses) with a designs.csv carrying per-design
metrics (plddt, i_ptm, pae, ...) for cheap triage. Structures are already in
the campaign A/B chain convention.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import subprocess
from typing import Any, ClassVar
import uuid

import kernel.step as step
from kernel.process import cache_environment
from kernel.config import ROOT, load_config
from kernel.utils import write_json

from .base import ToolContext, ToolRequest, ToolResult
from .registry import ToolRegistry


PYTHON = ROOT / "assets/envs/germinal/bin/python"
RUNNER = ROOT / "assets/sources/germinal/run_germinal.py"
RUNTIME = ROOT / "src/lab/tools/germinal_runtime.py"
SOURCE_CONFIGS = ROOT / "assets/sources/germinal/configs"
CHAI_DOWNLOADS = ROOT / "assets/models/germinal/chai/downloads"
AF_PARAMS = ROOT / "assets/models/bindcraft2/alphafold"

ACTIONS: dict[str, dict[str, Any]] = {
    "generate": {
        "description": (
            "Run the pinned Germinal iterative design pipeline on the campaign target: "
            "AF2-style gradient hallucination with AbLang guidance and AbMPNN redesign, "
            "scored through a pinned Chai-1 structure model. Returns accepted designs "
            "(Germinal's own filters) and redesign candidates (near-misses) with their "
            "metrics for triage. Designs are hypotheses, not passes: register them and "
            "run the fixed evaluator."
        ),
        "fields": {
            "max_trajectories": "hallucination attempts, 1..64 (default 8)",
            "max_passing_designs": "stop after this many accepted designs (default 2)",
        },
    },
}


@dataclass(frozen=True)
class GerminalTool:
    name: str = "germinal"
    description: str = ("Pinned Germinal iterative VHH designer (Chai-1 structure model). "
                        "Generation is not evaluation.")
    timeout: float = 7200.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action != "generate":
            raise ValueError(f"unknown germinal action: {request.action}")
        settings = _settings(request.payload)
        return self._generate(settings, context)

    def _generate(self, settings: dict[str, Any], context: ToolContext) -> ToolResult:
        config = load_config()
        gpus = list(config.get("gpu_ids") or ())
        if not gpus:
            raise ValueError("This campaign context has no GPUs")
        spec = _site_spec(context)
        target_pdb = Path(context.workspace.context()["target"]["antigen_structure_path"])
        for path in (PYTHON, RUNNER, SOURCE_CONFIGS / "run/vhh_pdl1.yaml",
                     SOURCE_CONFIGS / "filter", CHAI_DOWNLOADS, AF_PARAMS, target_pdb):
            if not path.exists():
                raise ValueError(f"Germinal component is missing: {path}")

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        relative = Path("artifacts") / "germinal" / run_id
        directory = context.workspace.path(relative)
        experiment_name = f"kangti_{run_id}"
        host = os.environ.get("KANGTI_HOST") or context.workspace.context().get("host")

        # Reject dependency drift before consuming a queue slot. GPU validation
        # is repeated by the runtime entry point on the actual leased device.
        try:
            checked = subprocess.run([str(PYTHON), str(RUNTIME), "--check-packages"],
                                     capture_output=True, text=True, timeout=30,
                                     env=_environment(None))
        except (OSError, subprocess.TimeoutExpired) as exc:
            return _failure(context, directory, error=f"Germinal environment check could not run: {exc}",
                            outputs={"run_id": run_id}, environment_error=True)
        if checked.returncode:
            return _failure(context, directory, error=checked.stderr.strip() or "Germinal package check failed",
                            outputs={"run_id": run_id}, environment_error=True)

        def prepare(work: Path) -> None:
            _build_config_dir(work, context, spec, target_pdb, experiment_name)

        argv = [
            str(PYTHON), "-u", str(RUNTIME),
            "--config-path", str(directory / "configs"),
            "--config-name", "config",
            f"run=vhh_pdl1",
            f"target={context.campaign.target}",
            f"filter/initial=vhh_pdl1",
            f"filter/final=vhh_pdl1",
            f"af_params_dir={AF_PARAMS}",
            f"experiment_name={experiment_name}",
            f"max_trajectories={settings['max_trajectories']}",
            f"max_hallucinated_trajectories={settings['max_trajectories']}",
            f"max_passing_designs={settings['max_passing_designs']}",
        ]
        record, _ = step.run(
            ROOT, directory, argv,
            environment=lambda uuid_value: _environment(uuid_value),
            timeout=self.timeout, gpus=gpus,
            minimum_free_mb=config["minimum_free_gpu_mb"], host=host, cwd=directory,
            record={"tool": "germinal", "target": context.campaign.target,
                    **settings},
            prepare=prepare,
        )
        base_outputs = {"run_id": run_id,
                        "step_record": _relative(context, directory / "step.json")}
        if record.get("status") != "completed":
            stderr = directory / "logs/stderr.log"
            diagnostic = stderr.read_text(errors="replace") if stderr.exists() else ""
            from .germinal_runtime import FAILURE_PREFIX
            environment_errors = [line for line in diagnostic.splitlines() if line.startswith(FAILURE_PREFIX)]
            return _failure(context, directory,
                            error=environment_errors[-1] if environment_errors else f"Germinal ended with status {record.get('status')}",
                            environment_error=bool(environment_errors),
                            outputs=base_outputs | {"process": record.get("process")})
        try:
            outputs = _materialize(context, directory, experiment_name)
        except Exception as exc:
            return _failure(context, directory,
                            error=f"{type(exc).__name__}: {exc}", outputs=base_outputs)
        from .diagnostics import germinal_execution
        diagnostics = germinal_execution(directory, outputs.get("run_summary"))
        outputs = base_outputs | outputs | {"execution_evidence": diagnostics}
        if diagnostics["errors"] and not outputs["designs"]:
            message = diagnostics["errors"][0]["message"]
            return _failure(context, directory,
                            error="Germinal had internal execution failures and produced no valid designs: "
                                  + message, outputs=outputs,
                            environment_error="DNN library initialization failed" in message)
        write_json(directory / "designs.json", {"tool": self.name, **outputs})
        outputs["designs_index"] = _relative(context, directory / "designs.json")
        status = "completed"
        return ToolResult(status=status, outputs=outputs,
                          artifacts=(_relative(context, directory),))


def germinal_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(GerminalTool())
    return registry


def _site_spec(context: ToolContext) -> dict:
    return context.workspace.context()["target"]


def _build_config_dir(work: Path, context: ToolContext, spec: dict,
                      target_pdb: Path, experiment_name: str) -> None:
    configs = work / "configs"
    (configs / "run").mkdir(parents=True)
    (configs / "target").mkdir(parents=True)
    (configs / "filter").mkdir(parents=True)
    # The upstream pipeline also writes target-specific starting complexes to
    # pdb_dir. Keep it private: shared complexes may belong to another site or
    # construct, and the source tree is read-only on remote workers.
    pdbs = work / "pdbs"
    pdbs.mkdir()
    shutil.copy2(ROOT / "assets/sources/germinal/pdbs/nb.pdb", pdbs / "nb.pdb")
    # Production run config with the local structure model pinned to Chai-1
    # (weights local; protenix env and AF3 singularity are not installed).
    run = (SOURCE_CONFIGS / "run" / "vhh_pdl1.yaml").read_text(encoding="utf-8")
    run = run.replace('structure_model: "protenix"', 'structure_model: "chai"')
    (configs / "run" / "vhh_pdl1.yaml").write_text(run, encoding="utf-8")
    shutil.copytree(SOURCE_CONFIGS / "filter", configs / "filter", dirs_exist_ok=True)
    hotspots = spec.get("hotspots") or []
    if not hotspots:
        raise ValueError(f"target {context.campaign.target} has no hotspots for Germinal")
    residue = _hotspot_residue(target_pdb, hotspots[0])
    (configs / "target" / f"{context.campaign.target}.yaml").write_text(
        f"# @package target\n"
        f"target_name: \"{context.campaign.target}\"\n"
        f"target_pdb_path: \"{target_pdb}\"\n"
        f"target_chain: \"A\"\n"
        f"binder_chain: \"B\"\n"
        f"target_hotspots: \"{','.join(f'A{int(p)}' for p in hotspots)}\"\n"
        f"hotspot_residue: \"{residue}\"\n",
        encoding="utf-8")
    (configs / "config.yaml").write_text(
        f"# @package _global_\n"
        f"defaults:\n"
        f"  - run: vhh_pdl1\n"
        f"  - target: {context.campaign.target}\n"
        f"  - filter/initial: vhh_pdl1\n"
        f"  - filter/final: vhh_pdl1\n"
        f"  - _self_\n"
        f"  - override hydra/hydra_logging: disabled\n"
        f"  - override hydra/job_logging: disabled\n"
        f"project_dir: \".\"\n"
        f"results_dir: \"results\"\n"
        f"experiment_name: \"{experiment_name}\"\n"
        f"run_config: \"\"\n"
        f"max_trajectories: 1\n"
        f"max_hallucinated_trajectories: 1\n"
        f"max_passing_designs: 1\n"
        f"pdb_dir: \"pdbs\"\n"
        f"af_params_dir: \"\"\n"
        f"dssp_path: \"{ROOT / 'assets/sources/germinal/params/dssp'}\"\n"
        f"dalphaball_path: \"{ROOT / 'assets/sources/germinal/params/DAlphaBall.gcc'}\"\n"
        f"hydra:\n"
        f"  output_subdir: null\n"
        f"  run:\n"
        f"    dir: .\n",
        encoding="utf-8")


def _hotspot_residue(target_pdb: Path, position: int) -> str:
    """Resolve a hotspot's one-letter code from ATOM records, no Bio needed."""
    three_to_one = {
        "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
        "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
        "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
        "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
    }
    wanted = str(int(position))
    for line in target_pdb.read_text(encoding="utf-8").splitlines():
        if line.startswith(("ATOM  ", "HETATM")) and len(line) >= 27:
            if line[21] == "A" and line[22:27].strip() == wanted:
                letter = three_to_one.get(line[17:20].strip())
                if letter is None:
                    raise ValueError(
                        f"hotspot {position} is not a canonical amino acid")
                return f"{letter}{wanted}"
    raise ValueError(f"hotspot {position} not found in {target_pdb}")


def _settings(payload) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    allowed = set(ACTIONS["generate"]["fields"])
    unknown = set(payload) - allowed
    if unknown:
        raise ValueError(f"unknown generate fields: {sorted(unknown)}")
    trajectories = payload.get("max_trajectories", 8)
    passing = payload.get("max_passing_designs", 2)
    if type(trajectories) is not int or not 1 <= trajectories <= 64:
        raise ValueError("max_trajectories must be an integer between 1 and 64")
    if type(passing) is not int or not 1 <= passing <= 16:
        raise ValueError("max_passing_designs must be an integer between 1 and 16")
    return {"max_trajectories": trajectories, "max_passing_designs": passing}


def _environment(uuid_value) -> dict[str, str]:
    environment = {
        key: value for key, value in os.environ.items()
        if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV",
                       "CUDA_VISIBLE_DEVICES")
    }
    environment.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "JAX_PLATFORMS": "cuda",
        "XLA_PYTHON_CLIENT_PREALLOCATE": "false",
        "MPLBACKEND": "Agg",
        "HYDRA_FULL_ERROR": "1",
        "CHAI_DOWNLOADS_DIR": str(CHAI_DOWNLOADS),
        "HF_HOME": str(ROOT / "assets/cache/huggingface"),
        "TORCH_HOME": str(ROOT / "assets/cache/torch"),
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    cache_environment(environment, ROOT)
    return environment


def _materialize(context: ToolContext, directory: Path, experiment_name: str) -> dict:
    results = directory / "results" / experiment_name
    if not results.is_dir():
        raise ValueError(f"Germinal results directory missing: {results}")
    designs, rejected = [], []
    for category in ("accepted", "redesign_candidates"):
        csv_path = results / category / "designs.csv"
        if not csv_path.is_file():
            continue
        import csv
        with csv_path.open(newline="", encoding="utf-8") as stream:
            for row in csv.DictReader(stream):
                name = row.get("design_name")
                sequence = row.get("trajectory_sequence")
                if not name or not sequence:
                    rejected.append({"id": name, "error": "incomplete csv row",
                                     "category": category})
                    continue
                source = results / category / "structures" / f"{name}.pdb"
                if not source.is_file():
                    rejected.append({"id": name, "error": "structure file missing",
                                     "category": category})
                    continue
                output = directory / "designs" / f"{name}-ab.pdb"
                output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, output)
                designs.append({
                    "id": name,
                    "category": "accepted" if category == "accepted"
                                else "redesign_candidate",
                    "sequence": sequence,
                    "structure_file": _relative(context, output),
                    "metrics": {key: _scalar(row[key]) for key in
                                ("plddt", "i_ptm", "i_pae", "ptm", "pae", "abmpnn_score")
                                if key in row},
                })
    summary_path = results / "run_summary.txt"
    return {"designs": designs, "rejected": rejected,
            "results_dir": _relative(context, results),
            "run_summary": summary_path.read_text(encoding="utf-8")
                           if summary_path.is_file() else None}


def _scalar(value):
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return text


def _relative(context: ToolContext, path: Path) -> str:
    return path.relative_to(context.workspace.root).as_posix()


def _failure(context: ToolContext, directory: Path, *, error: str,
             outputs: dict[str, Any], environment_error: bool = False) -> ToolResult:
    value = {"error": error, **outputs}
    write_json(directory / "failure.json", value)
    return ToolResult(status="failed", outputs=value,
                      error_kind="environment_error" if environment_error else "tool_error",
                      retryable=not environment_error,
                      artifacts=(_relative(context, directory),))
