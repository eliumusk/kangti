"""BindCraft2 generator: gradient-based VHH binder design (PacesaLab).

Pinned commit 5bac63cd (assets/envs/bindcraft2, jax 0.11.2 + cuda12; AF2 params
pinned via BINDCRAFT_AF2_PARAMS). `lab bindcraft2` runs a design campaign in
the VHH modality with forced targeting on the campaign's target chain, then
materializes every ACCEPTED design from ``3_Ranked`` into candidate-ready A/B
PDBs plus the ranking metrics CSV.

Output contract (verified 2026-10-25/26, runs/20261025-bindcraft2-*):
- ``1_Trajectories/`` design-loop intermediates — the antigen scaffold with
  forced-targeting polylysine tags. NOT binder sequences; never read them as
  candidates (the historical 'antigen-like output' confusion).
- ``3_Ranked/!_Ranked.csv`` accepted designs ranked by i_pDAE, with per-design
  metrics (i_pTM, pLDDT, ...). ``<design>.cif`` complex structures live beside
  it; chains are named ``target``/``binder`` internally and relabeled A/B.
- Zero accepted designs is a legitimate outcome (acceptance ~1-5% per paper):
  the tool reports ``completed`` with the funnel statistics, not ``failed``.

Generated designs are hypotheses, not passes: register them and run the fixed
evaluator before drawing conclusions.
"""
from __future__ import annotations

from dataclasses import dataclass
import csv
import json
import os
from pathlib import Path
import shutil
import sys
import uuid
from typing import Any, ClassVar

import kernel.step as step
from kernel.process import cache_environment
from kernel.config import ROOT, load_config
from kernel.utils import read_json, write_json

from .base import ToolContext, ToolRequest, ToolResult
from .registry import ToolRegistry

PYTHON = ROOT / "assets/envs/bindcraft2/bin/python"
BINDCRAFT = ROOT / "assets/envs/bindcraft2/bin/bindcraft"
AF2_PARAMS = ROOT / "assets/models/bindcraft2/alphafold"
SETTINGS_TEMPLATE = ROOT / "assets/sources/bindcraft2/settings.vhh.template.json"
COMMIT = "5bac63cd2d4e7ed3d5077ba4fc5966e0352038e4"

ACTIONS: dict[str, dict[str, Any]] = {
    "design": {
        "description": (
            "Run a pinned BindCraft2 VHH design campaign with forced targeting on "
            "this campaign's target chain. Gradient-based design (AF2 complex + "
            "ProteinMPNN + annealing); a different search paradigm from the "
            "diffusion generators. Outputs candidate-ready A/B PDBs for every "
            "ACCEPTED design plus the ranking metrics CSV for cheap triage. "
            "High cost: a batch can take tens of minutes or longer on one GPU, and "
            "candidates are returned at batch completion. Use for a specific design "
            "hypothesis with sufficient time for subsequent V4 evaluation; start with "
            "a small trajectory budget before committing to a long search. Optional. "
            "Acceptance is ~1-5%: zero accepted designs is a legitimate result. "
            "Generated designs are hypotheses, not passes."
        ),
        "fields": {
            "final_designs": "accepted designs to aim for, 1..20 (default 2)",
            "max_trajectories": "design trajectories budget, 1..200 (default 40)",
            "hotspots": "comma-separated target residue numbers "
                        "(default: the campaign target spec hotspots)",
        },
    },
}


@dataclass(frozen=True)
class Bindcraft2Tool:
    name: str = "bindcraft2"
    description: str = (
        "Pinned BindCraft2 gradient-based VHH designer (VHH modality, forced "
        "targeting). Hypotheses, not passes."
    )
    timeout: float = 7500.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action != "design":
            raise ValueError(f"unknown bindcraft2 action: {request.action}")
        settings = _settings(request.payload, context)
        return self._design(settings, context)

    def _design(self, settings: dict[str, Any], context: ToolContext) -> ToolResult:
        config = load_config()
        gpus = list(config.get("gpu_ids") or ())
        if not gpus:
            raise ValueError("This campaign context has no GPUs")
        for path, label in ((BINDCRAFT, "bindcraft CLI"), (AF2_PARAMS, "AF2 params")):
            if not path.exists():
                raise ValueError(f"BindCraft2 {label} is missing: {path}")
        target = Path(context.workspace.context()["target"]["antigen_structure_path"])
        if not target.is_file():
            raise ValueError(f"target structure is missing: {target}")

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        relative_directory = Path("artifacts") / "bindcraft2" / run_id
        directory = context.workspace.path(relative_directory)
        project = directory / "results"
        settings_path = directory / "settings.json"
        host = os.environ.get("KANGTI_HOST") or context.workspace.context().get("host")

        processes = int(os.environ.get("KANGTI_BINDCRAFT_PROCESSES", "1"))
        native_workers = int(os.environ.get("KANGTI_BINDCRAFT_WORKERS_PER_GPU", "1"))
        if not 1 <= processes <= 8 or not 1 <= native_workers <= 4:
            raise ValueError("BindCraft2 processes must be 1..8 and workers per GPU 1..4")

        def prepare(path: Path) -> None:
            payload = {
                "targets": [{"name": context.campaign.target,
                             "target_path": str(target),
                             "chains": "A",
                             "hotspots": settings["hotspots"]}],
                "modality": "VHH",
                "forced_targeting": True,
                "number_of_final_designs": settings["final_designs"],
                "max_trajectories": settings["max_trajectories"],
                "project_folder": str(project),
            }
            if processes > 1 or native_workers > 1:
                payload.update(auto_multi_gpu=True, workers_per_gpu=native_workers,
                               design_workers=native_workers, resume=True)
            settings_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        argv = [str(BINDCRAFT), "design", str(settings_path)]
        execution = dict(
            environment=lambda uuid_value: _environment(uuid_value),
            timeout=self.timeout, gpus=gpus,
            minimum_free_mb=config["minimum_free_gpu_mb"], host=host, cwd=directory,
            record={"tool": "bindcraft2", "commit": COMMIT,
                    "target": context.campaign.target,
                    "final_designs": settings["final_designs"],
                    "max_trajectories": settings["max_trajectories"],
                    "hotspots": settings["hotspots"],
                    "worker_processes": processes, "workers_per_gpu": native_workers},
        )
        if processes > 1:
            record = _run_processes(ROOT, directory, argv, processes, project,
                                    prepare=prepare, **execution)
        else:
            record, _ = step.run(ROOT, directory, argv, prepare=prepare, **execution)
        base_outputs = {
            "run_id": run_id,
            "settings": _relative(context, settings_path),
            "step_record": _relative(context, directory / "step.json"),
        }
        if record.get("status") != "completed":
            return _failure(directory, context,
                            error=f"BindCraft2 ended with status {record.get('status')}",
                            outputs=base_outputs)
        try:
            outputs = _materialize(context, directory, project, base_outputs)
        except Exception as exc:  # conversion failures must not lose the run
            return _failure(directory, context,
                            error=f"materialization failed: {type(exc).__name__}: {exc}",
                            outputs=base_outputs)
        return ToolResult(status="completed", outputs=outputs,
                          artifacts=(_relative(context, directory),))


def _settings(payload, context: ToolContext) -> dict[str, Any]:
    payload = dict(payload or {})
    final_designs = payload.get("final_designs", 2)
    if type(final_designs) is not int or not 1 <= final_designs <= 20:
        raise ValueError("final_designs must be an integer in 1..20")
    max_trajectories = payload.get("max_trajectories", 40)
    if type(max_trajectories) is not int or not 1 <= max_trajectories <= 200:
        raise ValueError("max_trajectories must be an integer in 1..200")
    hotspots = payload.get("hotspots")
    if hotspots is None:
        site = context.workspace.context()["target"]
        hotspots = ",".join(str(h) for h in site.get("hotspots") or [])
        if not hotspots:
            raise ValueError("no hotspots in the target spec; pass --hotspots")
    elif not isinstance(hotspots, str) or not hotspots.replace(",", "").strip().isdigit():
        raise ValueError("hotspots must be comma-separated residue numbers")
    return {"final_designs": final_designs,
            "max_trajectories": max_trajectories, "hotspots": hotspots}


def _materialize(context: ToolContext, directory: Path, project: Path,
                 base_outputs: dict[str, Any]) -> dict[str, Any]:
    from biology.structures import cif_to_pdb, pdb_sequences

    def _normalized_cif(source: Path, target: Path) -> Path:
        # BindCraft2 CIFs omit _atom_site.occupancy, which Bio.PDB requires.
        # gemmi reads them leniently (occ defaults to 1.0); rewrite a
        # normalized mmCIF before the standard converter.
        import gemmi
        structure = gemmi.read_structure(str(source))
        document = gemmi.cif.Document()
        block = document.add_new_block("design")
        loop = block.init_mmcif_loop("_atom_site.", [
            "group_PDB", "id", "type_symbol", "label_atom_id", "label_alt_id",
            "label_comp_id", "label_asym_id", "label_entity_id", "label_seq_id",
            "pdbx_PDB_ins_code", "Cartn_x", "Cartn_y", "Cartn_z", "occupancy",
            "B_iso_or_equiv", "pdbx_PDB_model_num"])
        serial = 0
        for model_num, model in enumerate(structure, start=1):
            for chain in model:
                for residue in chain:
                    for atom in residue:
                        serial += 1
                        loop.add_row([
                            "ATOM", str(serial), atom.element.name,
                            atom.name, ".", residue.name, chain.name, "1",
                            str(residue.seqid.num), "?",
                            f"{atom.pos.x:.3f}", f"{atom.pos.y:.3f}",
                            f"{atom.pos.z:.3f}", f"{atom.occ:.2f}",
                            f"{atom.b_iso:.2f}", str(model_num)])
        document.write_file(str(target))
        return target

    ranked_csv = project / "3_Ranked" / "!_Ranked.csv"
    trajectories_csv = project / "1_Trajectories" / "!_Trajectories.csv"
    designs = []
    summary: dict[str, Any] = {"accepted": 0}
    if trajectories_csv.is_file():
        with open(trajectories_csv, newline="", encoding="utf-8") as stream:
            summary["trajectories"] = sum(1 for _ in csv.DictReader(stream))
    if ranked_csv.is_file():
        with open(ranked_csv, newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        summary["accepted"] = len(rows)
        outputs = directory / "designs"
        outputs.mkdir(exist_ok=True)
        for row in rows:
            design = (row.get("design") or "").strip()
            cif = project / "3_Ranked" / f"{design}.cif"
            if not design or not cif.is_file():
                continue
            pdb = outputs / f"{design}.pdb"
            sequences = cif_to_pdb(_normalized_cif(cif, outputs / f"{design}.norm.cif"),
                                   pdb, drop_zero=True)
            # internal chain names are target/binder; relabel to A/B
            names = sorted(sequences)
            if names == ["binder", "target"]:
                text = pdb.read_text(encoding="utf-8").splitlines()
                pdb.write_text(
                    "".join(
                        line[:21] + ("A" if line[21] == "t" else "B") + line[22:] + "\n"
                        if line.startswith(("ATOM", "HETATM")) else line + "\n"
                        for line in text), encoding="utf-8")
                sequences = pdb_sequences(pdb)
            if set(sequences) != {"A", "B"}:
                raise ValueError(
                    f"{design}: expected target/binder chains, got {sorted(sequences)}")
            designs.append({
                "id": f"bc2-{design[-12:]}",
                "sequence": sequences["B"],
                "structure_file": _relative(context, pdb),
                "metrics": {k: row[k] for k in
                            ("i_pTM", "pLDDT", "i_pDAE", "Hotspot_Contact_Fraction",
                             "Binder_pLDDT") if k in row},
                "rank": row.get("rank"),
            })
    write_json(directory / "candidates.json",
               [{"id": d["id"], "sequence": d["sequence"],
                 "structure_file": d["structure_file"]} for d in designs])
    return base_outputs | {
        "summary": summary,
        "candidates": _relative(context, directory / "candidates.json"),
        "designs": designs,
        "ranked_csv": _relative(context, ranked_csv) if ranked_csv.is_file() else None,
    }


def bindcraft2_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(Bindcraft2Tool())
    return registry


def _environment(uuid_value) -> dict[str, str]:
    environment = {
        key: value for key, value in os.environ.items()
        if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV",
                       "CUDA_VISIBLE_DEVICES")
    }
    environment.update({
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "BINDCRAFT_AF2_PARAMS": str(AF2_PARAMS),
        "XLA_PYTHON_CLIENT_PREALLOCATE": "false",
        "JAX_PLATFORMS": "cuda",
        "OMP_NUM_THREADS": "4",
        "OPENBLAS_NUM_THREADS": "4",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    cache_environment(environment, ROOT)
    return environment


def _run_processes(root, directory, argv, processes, project, *, prepare, **execution):
    from concurrent.futures import ThreadPoolExecutor
    import time
    from kernel.utils import now

    directory.mkdir(parents=True, exist_ok=False)
    prepare(directory)
    started = time.monotonic()

    def launch(index):
        request = dict(execution)
        request["record"] = dict(execution["record"], process_index=index)
        try:
            record, _ = step.run(root, directory / f"process-{index:02d}", argv, **request)
            return record
        except Exception as exc:
            return {"status": "failed", "error": f"{type(exc).__name__}: {exc}",
                    "process_index": index}

    with ThreadPoolExecutor(max_workers=processes, thread_name_prefix="bindcraft2") as pool:
        first = pool.submit(launch, 0)
        deadline = time.monotonic() + 120
        metadata = project / "campaign_metadata.json"
        while not metadata.is_file():
            if first.done():
                first.result()
                raise RuntimeError("BindCraft2 finished before creating campaign metadata")
            if time.monotonic() >= deadline:
                raise TimeoutError("BindCraft2 did not initialize the shared campaign")
            time.sleep(0.25)
        others = [pool.submit(launch, index) for index in range(1, processes)]
        workers = [first.result(), *[future.result() for future in others]]
    status = "completed" if all(record.get("status") == "completed" for record in workers) else "failed"
    record = dict(execution["record"], argv=[str(item) for item in argv], cwd=str(directory),
                  started_at=workers[0].get("started_at", now()), finished_at=now(),
                  status=status, workers=workers,
                  process={"status": status, "elapsed_seconds": round(time.monotonic() - started, 3)})
    write_json(directory / "step.json", record)
    return record


def _relative(context: ToolContext, path: Path) -> str:
    return path.relative_to(context.workspace.root).as_posix()


def _failure(directory: Path, context: ToolContext, *, error: str,
             outputs: dict[str, Any]) -> ToolResult:
    value = {"error": error, **outputs}
    write_json(directory / "failure.json", value)
    return ToolResult(status="failed", outputs=value,
                      artifacts=(_relative(context, directory),))
