"""Candidate generation actions and their object publication."""
from __future__ import annotations

from ..runtime.results import outcome


def run(ctx, op, request):
    params = dict(request["parameters"])
    parent_ids = []
    parent = None
    if op.method == "mpnn":
        path, parent = ctx.source(request)
        params["source"] = path
        if parent:
            parent_ids = [parent.candidate_id]
    elif request.get("source"):
        raise ValueError(f"{op.method} does not accept a parent structure")
    if op.method == "germinal":
        params = {"max_trajectories": params["trajectories"], "max_passing_designs": params["passing_designs"]}
    native, source = ctx.call(op.adapter, params)
    designs = native["samples"] if op.method == "mpnn" else native.get("designs", [])
    rows = [{"sequence": design["sequence"], "structure_file": design.get("structure_file"),
             "parent_ids": parent_ids, "source_structure_id": parent.id if parent else None,
             "metrics": design.get("metrics", {}),
             "source": source | {"native_id": design.get("id"), "category": "generated"}}
            for design in designs]
    ctx.emit("recording")
    batch = ctx.lab.register_batch(request["experiment"], op.method, rows,
                                   parameters=request["parameters"], source=source,
                                   rejected=native.get("rejected", []), job_id=ctx.job_id)
    diagnostics = native.get("execution_evidence") or {}
    result = ctx.batch_summary(batch)
    if diagnostics:
        result["execution_evidence"] = diagnostics
    production = "partial" if diagnostics.get("errors") else "produced" if batch.items else "empty"
    return outcome(result, production=production)
