"""RFantibody adapter: three-stage VHH design (rfdiffusion -> proteinmpnn -> rf2).

Pinned commit 3e5a5bb1 (2026-09-23, RosettaCommons/RFantibody). One `run` call
executes the full chain on one leased GPU and materializes candidate-ready A/B
complexes plus per-design metrics. Generation is a hypothesis: candidates must
still be registered and pass the fixed evaluator.

Output layout convention (from the vendor README): designs land in a quiver
(.qv) database; `qvextract` pulls PDBs. The final structures use chain H for
the designed binder and chain T for a renumbered copy of the target antigen,
so materialization rewrites them into the campaign's A/B convention with the
target chain restored to its original numbering, then verifies that the
antigen sequence matches the campaign target exactly.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
import re
import shlex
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


COMMIT = "3e5a5bb1"
BIN = ROOT / "assets/envs/rfantibody/bin"
WEIGHTS = ROOT / "assets/models/rfantibody"
FRAMEWORK = (ROOT / "assets/sources/rfantibody/scripts/examples/example_inputs"
             "/h-NbBCII10.pdb")
DEFAULT_LOOPS = "H1:7,H2:6,H3:5-13"

ACTIONS: dict[str, dict[str, Any]] = {
    "generate": {
        "description": (
            "Run the pinned RFantibody chain (rfdiffusion backbones -> ProteinMPNN "
            "CDR sequences -> RF2 refold) on one GPU and return candidate-ready A/B "
            "complexes. Framework stays fixed on the provided nanobody scaffold; "
            "hotspots come from the campaign target spec. Designs are hypotheses, "
            "not passes: register them and run the fixed evaluator."
        ),
        "fields": {
            "num_designs": "backbones before filtering, 1..128 (default 16)",
            "seqs_per_struct": "ProteinMPNN sequences per backbone, 1..8 (default 4)",
            "loops": "CDR length spec (default H1:7,H2:6,H3:5-13)",
        },
    },
}


@dataclass(frozen=True)
class RfantibodyTool:
    name: str = "rfantibody"
    description: str = (
        f"Pinned RFantibody {COMMIT} three-stage VHH generator. Generation is not evaluation.")
    timeout: float = 7200.0
    actions: ClassVar[dict[str, dict[str, Any]]] = ACTIONS

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        if request.action != "generate":
            raise ValueError(f"unknown rfantibody action: {request.action}")
        settings = _settings(request.payload)
        return self._generate(settings, context)

    def _generate(self, settings: dict[str, Any], context: ToolContext) -> ToolResult:
        config = load_config()
        gpus = list(config.get("gpu_ids") or ())
        if not gpus:
            raise ValueError("This campaign context has no GPUs")
        target_pdb = Path(context.workspace.context()["target"]["antigen_structure_path"])
        hotspots = _hotspots(context)
        for path in (BIN / "rfdiffusion", BIN / "proteinmpnn", BIN / "rf2",
                     BIN / "qvextract", WEIGHTS, FRAMEWORK, target_pdb):
            if not path.exists():
                raise ValueError(f"RFantibody component is missing: {path}")

        run_id = f"run-{uuid.uuid4().hex[:12]}"
        relative = Path("artifacts") / "rfantibody" / run_id
        directory = context.workspace.path(relative)
        host = os.environ.get("KANGTI_HOST") or context.workspace.context().get("host")

        def prepare(work: Path) -> None:
            work.joinpath("final").mkdir()
            work.joinpath("hydra", "rfdiffusion").mkdir(parents=True)
            work.joinpath("hydra", "rf2").mkdir(parents=True)

        argv = ["bash", "-c", _pipeline(directory, target_pdb, hotspots, settings)]
        record, _ = step.run(
            ROOT, directory, argv,
            environment=lambda uuid_value: _environment(uuid_value, directory),
            timeout=self.timeout, gpus=gpus,
            minimum_free_mb=config["minimum_free_gpu_mb"], host=host, cwd=directory,
            record={"tool": "rfantibody", "commit": COMMIT,
                    "target": context.campaign.target, "hotspots": hotspots,
                    **settings},
            prepare=prepare,
        )
        base_outputs = {
            "run_id": run_id,
            "step_record": _relative(context, directory / "step.json"),
        }
        if record.get("status") != "completed":
            return _failure(context, directory,
                            error=f"RFantibody pipeline ended with status {record.get('status')}",
                            outputs=base_outputs | {"process": record.get("process")})
        try:
            outputs = _materialize(context, directory)
        except Exception as exc:
            return _failure(context, directory,
                            error=f"{type(exc).__name__}: {exc}", outputs=base_outputs)
        outputs = base_outputs | outputs
        write_json(directory / "designs.json",
                   {"tool": self.name, "commit": COMMIT, **outputs})
        outputs["designs_index"] = _relative(context, directory / "designs.json")
        status = "completed"
        artifacts = (_relative(context, directory),)
        return ToolResult(status=status, outputs=outputs, artifacts=artifacts)


def rfantibody_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(RfantibodyTool())
    return registry


def _pipeline(directory: Path, target_pdb: Path, hotspots: str,
             settings: dict[str, Any]) -> str:
    loops = settings["loops"]
    return (
        f"set -euo pipefail\n"
        f"rfdiffusion -t {target_pdb} -f {FRAMEWORK} -q {directory}/1_rfdiffusion.qv "
        f"-n {settings['num_designs']} -l {shlex.quote(loops)} -h {hotspots} "
        f"--no-trajectory -e hydra.run.dir={directory}/hydra/rfdiffusion\n"
        f"proteinmpnn -q {directory}/1_rfdiffusion.qv --output-quiver {directory}/2_proteinmpnn.qv "
        f"-n {settings['seqs_per_struct']} -t 0.2 -l H1,H2,H3 --debug\n"
        f"rf2 -q {directory}/2_proteinmpnn.qv --output-quiver {directory}/3_rf2.qv -r 10 "
        f"--hotspot-show-prop 0.0 -e hydra.run.dir={directory}/hydra/rf2\n"
        f"qvextract {directory}/3_rf2.qv -o ./final --force\n"
        + shlex.join([str(ROOT / 'assets/envs/biology/bin/python'),
                      str(ROOT / 'src/lab/tools/artifact_index.py'),
                      '--root',str(directory),'--output',str(directory/'artifact-index.json'),
                      '--glob','final/*.pdb']) + '\n'
    )


def _hotspots(context: ToolContext) -> str:
    hotspots = context.workspace.context()["target"].get("hotspots") or []
    if not hotspots:
        raise ValueError("RFantibody requires target site hotspots")
    return ",".join(f"A{int(position)}" for position in hotspots)


def _settings(payload) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    allowed = set(ACTIONS["generate"]["fields"])
    unknown = set(payload) - allowed
    if unknown:
        raise ValueError(f"unknown generate fields: {sorted(unknown)}")
    num_designs = payload.get("num_designs", 16)
    seqs = payload.get("seqs_per_struct", 4)
    if type(num_designs) is not int or not 1 <= num_designs <= 128:
        raise ValueError("num_designs must be an integer between 1 and 128")
    if type(seqs) is not int or not 1 <= seqs <= 8:
        raise ValueError("seqs_per_struct must be an integer between 1 and 8")
    loops = payload.get("loops", DEFAULT_LOOPS)
    if not isinstance(loops, str) or not re.fullmatch(r"H1:\d+(?:-\d+)?,H2:\d+(?:-\d+)?,H3:\d+(?:-\d+)?", loops):
        raise ValueError("loops must contain H1,H2,H3 numeric lengths/ranges")
    return {"num_designs": num_designs, "seqs_per_struct": seqs,
            "loops": loops}


def _environment(uuid_value, directory: Path) -> dict[str, str]:
    environment = {
        key: value for key, value in os.environ.items()
        if key not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV",
                       "CUDA_VISIBLE_DEVICES", "JAX_PLATFORMS")
    }
    environment["PATH"] = f"{BIN}{os.pathsep}{environment.get('PATH', '')}"
    environment.update({
        # The upstream CLI runs subprocesses in PROJECT_ROOT, where MPNN
        # writes temp.pdb. Give each run a writable root while keeping scripts
        # and weights pinned and read-only; concurrent runs cannot collide.
        "RFANTIBODY_ROOT": str(directory),
        "RFANTIBODY_SCRIPTS": str(ROOT / "assets/sources/rfantibody/scripts"),
        "RFANTIBODY_WEIGHTS": str(WEIGHTS),
        "CUDA_VISIBLE_DEVICES": uuid_value or "",
        "PYTHONDONTWRITEBYTECODE": "1",
        "OMP_NUM_THREADS": "4",
    })
    cache_environment(environment, ROOT)
    return environment


def _materialize(context: ToolContext, directory: Path) -> dict[str, Any]:
    site = context.workspace.context()["target"]
    target_sequence = site["chain_sequences"]["A"]

    final = directory / "final"
    from .artifact_index import published_files
    pdbs = published_files(directory, directory / 'artifact-index.json')
    if not pdbs:
        raise ValueError(f"RFantibody final directory is empty: {final}")
    request = directory / "conversion-request.json"
    results = directory / "conversion-results.json"
    write_json(request, {
        "target_sequence": target_sequence,
        "output": str(results),
        "designs": [{"pdb": str(path)} for path in pdbs],
    })
    program = _CONVERT_PROGRAM
    environment = os.environ.copy()
    environment.update({"PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1"})
    process = subprocess.run(
        [str(ROOT / "assets/envs/biology/bin/python"), "-c", program, str(request)],
        cwd=directory, env=environment, capture_output=True, text=True,
        errors="replace", timeout=600,
    )
    (directory / "conversion.stdout.log").write_text(process.stdout, encoding="utf-8")
    (directory / "conversion.stderr.log").write_text(process.stderr, encoding="utf-8")
    if process.returncode != 0 or not results.is_file():
        detail = process.stderr.strip() or process.stdout.strip() or "no output"
        raise RuntimeError(f"RFantibody structure conversion failed: {detail}")

    converted = json.loads(results.read_text(encoding="utf-8"))
    if len(converted) != len(pdbs):
        raise ValueError("conversion did not return one result per design")
    designs, rejected = [], []
    for source, outcome in zip(pdbs, converted):
        name = source.stem
        if outcome.get("status") != "completed":
            rejected.append({"id": name, "error": outcome.get("error")})
            continue
        output = outcome["output"]
        designs.append({
            "id": name,
            "sequence": outcome["sequence"],
            "structure_file": _relative(context, Path(output)),
            "source_pdb": _relative(context, source),
            "metrics": {"rf2": outcome.get("metrics")},
        })
    return {"designs": designs, "rejected": rejected,
            "final_dir": _relative(context, final)}


# Runs under the biology interpreter. Rewrites chain H->B and chain T->A with
# the target numbering restored, then verifies both sequences.
_CONVERT_PROGRAM = r'''
import json
import sys
from pathlib import Path

from Bio.Data.PDBData import protein_letters_3to1
from Bio.PDB import PDBIO, PDBParser

request = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
target_sequence = request["target_sequence"]
answers = []
for item in request["designs"]:
    try:
        structure = PDBParser(QUIET=True).get_structure("d", item["pdb"])
        chains = {chain.id: chain for chain in structure[0]}
        if "H" not in chains or "T" not in chains:
            raise ValueError("design must contain designed chain H and target chain T")
        binder = chains["H"]
        target = chains["T"]
        target_residues = [r for r in target if r.resname in protein_letters_3to1]
        sequence = "".join(protein_letters_3to1[r.resname] for r in target_residues)
        if sequence != target_sequence:
            raise ValueError("design target chain does not match the campaign antigen")
        # restore original target numbering 1..N
        offset = 1 - target_residues[0].id[1]
        for residue in target_residues:
            residue.id = (" ", residue.id[1] + offset, " ")
        binder.id = "B"
        target.id = "A"
        # enforce chain order A then B
        model = structure[0]
        model.detach_child("A")
        model.detach_child("B")
        model.add(target)
        model.add(binder)
        output = Path(item["pdb"]).with_name(Path(item["pdb"]).stem + "-ab.pdb")
        writer = PDBIO()
        writer.set_structure(structure)
        writer.save(str(output))
        binder_sequence = "".join(
            protein_letters_3to1[r.resname] for r in binder
            if r.resname in protein_letters_3to1)
        answers.append({
            "status": "completed",
            "output": str(output),
            "sequence": binder_sequence,
            "metrics": {"target_residues": len(target_residues),
                        "binder_residues": len(binder_sequence)},
        })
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
