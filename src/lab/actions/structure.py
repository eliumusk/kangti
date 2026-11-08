"""Structure preparation, repacking and pose perturbation actions."""
from __future__ import annotations

from copy import deepcopy
from ..domain import new_id
from ..runtime.results import outcome


def run(ctx, op, request):
    if op.method == "prepare":
        return prepare(ctx, request)
    params = dict(request["parameters"])
    rows = []
    if op.method == "repack":
        selected = ctx.lab.resolve(request["refs"], require_structure=False)
        if not selected:
            raise ValueError("repack requires at least one candidate")
        path, parent = ctx.source(request)
        for candidate, _old in selected:
            native, source = ctx.call("design", params | {"sequence": candidate.sequence, "source": path})
            rows.append({"sequence": candidate.sequence, "structure_file": native["structure_file"],
                         "parent_structure_id": parent.id if parent else None,
                         "source_structure_id": parent.id if parent else None, "source": source})
    else:
        selected = ctx.lab.resolve(request["refs"])
        if len(selected) != 1:
            raise ValueError("perturb requires exactly one structure")
        candidate, old = selected[0]
        native, source = ctx.call("perturb", params | {"source": old.path})
        rows = [{"sequence": candidate.sequence, "structure_file": item["structure_file"],
                 "parent_structure_id": old.id, "source": source | {"variant": item}}
                for item in native["variants"]]
    batch = ctx.lab.register_batch(request["experiment"], op.name, rows,
                                   parameters=params, source={"tool": op.name}, job_id=ctx.job_id)
    return outcome(ctx.batch_summary(batch), production="produced" if batch.items else "empty")


def prepare(ctx, request):
    from Bio.PDB import PDBParser, MMCIFParser, PDBIO, Structure as BioStructure, Model
    from biology.structures import pdb_sequences

    source = ctx.lab.workspace.path(request.get("file", ""))
    parser = MMCIFParser(QUIET=True) if source.suffix.lower() in {".cif", ".mmcif"} else PDBParser(QUIET=True)
    raw = parser.get_structure("input", str(source))
    params = request["parameters"]
    models = list(raw)
    if params["model_index"] >= len(models):
        raise ValueError("model_index is outside input structure")
    model = models[params["model_index"]]
    if params["target_chain"] == params["binder_chain"]:
        raise ValueError("Target and binder chains must differ")
    normalized = BioStructure.Structure("prepared")
    out_model = Model.Model(0)
    normalized.add(out_model)
    mapping = {}
    for output_id, input_id in (("A", params["target_chain"]), ("B", params["binder_chain"])):
        if input_id not in model:
            raise ValueError(f"Input chain {input_id} is missing")
        chain = deepcopy(model[input_id])
        chain.detach_parent()
        chain.id = output_id
        residues = list(chain)
        for i, residue in enumerate(residues, 1):
            if residue.id[0] != " ":
                raise ValueError("Non-protein residues require explicit input preparation")
            if residue.is_disordered() or any(atom.is_disordered() for atom in residue):
                raise ValueError("Alternate residues/atoms require explicit selection")
            old_id = list(residue.id)
            residue.id = (" ", -i, " ")
            mapping[f"{output_id}:{i}"] = {"chain": input_id, "residue": old_id}
        for i, residue in enumerate(residues, 1):
            residue.id = (" ", i, " ")
        out_model.add(chain)
    path = ctx.lab.workspace.artifacts_dir / "prepared" / f"{new_id('prepare')}.pdb"
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = PDBIO()
    writer.set_structure(normalized)
    writer.save(str(path))
    chains = pdb_sequences(path)
    batch = ctx.lab.register_batch(request["experiment"], "prepare", [{"sequence": chains["B"], "structure_file": str(path)}],
                                   parameters=params, source={"tool": "structure.prepare",
                                                             "input_file": str(source.relative_to(ctx.lab.workspace.root)),
                                                             "residue_mapping": mapping}, job_id=ctx.job_id)
    return outcome(ctx.batch_summary(batch), production="produced")
