"""Read-only inspection action."""


def run(ctx, _op, request):
    from biology.structures import pdb_sequences
    rows = []
    if not request["refs"]:
        raise ValueError("inspect requires at least one input object")
    for candidate, structure in ctx.lab.resolve(request["refs"], require_structure=False, allow_prediction=True):
        item = {"candidate_id": candidate.id, "sequence": candidate.sequence, "length": len(candidate.sequence),
                "structure_id": structure.id if structure else None}
        if structure:
            item["chains"] = pdb_sequences(ctx.lab.workspace.path(structure.path))
            item["structure_valid"] = True
        if request["parameters"]["number"]:
            item["numbering"], _ = ctx.call("number", {"sequence": candidate.sequence})
        rows.append(item)
    return {"execution": "succeeded", "production": "not_applicable", "data": {"items": rows}}
