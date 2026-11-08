"""Prediction and supplementary measurement publication."""
from __future__ import annotations

from ..domain import Prediction, new_id
from ..runtime.results import outcome
from kernel.utils import now


def predict(ctx, op, request):
    selected = ctx.lab.resolve(request["refs"], require_structure=False, allow_prediction=True)
    if not selected:
        raise ValueError("predict needs candidate IDs")
    ids = []
    for candidate, structure in selected:
        if op.method == "af3":
            native, source = ctx.call("predict", {"sequence": candidate.sequence})
            from biology.structures import cif_to_pdb
            from pathlib import Path
            raw_path = Path(native["artifacts"]["structure"])
            if not raw_path.is_absolute():
                raw_path = ctx.lab.workspace.path(str(raw_path))
            path = raw_path.with_name(raw_path.stem + "-lab.pdb")
            cif_to_pdb(raw_path, path)
            metrics = native["metrics"]
            protocol = ctx.lab.workspace.context()["reward"]["measurement_protocol"]
        else:
            if structure is None:
                raise ValueError(f"{op.method} requires an A/B input structure")
            native, source = ctx.call(op.method, request["parameters"] | {"structure": structure.path})
            directory = ctx.lab.workspace.path(native["step_record"]).parent
            path = directory / native["prediction"]
            metrics = native.get("metrics") or native["summary"]
            protocol = request["parameters"]
        batch = ctx.lab.register_batch(request["experiment"], op.name, [{"sequence": candidate.sequence,
                                                                         "structure_file": str(path)}],
                                      source=source, role="prediction", job_id=ctx.job_id)
        prediction = Prediction(id=new_id("pred"), created_at=now(), candidate_id=candidate.id,
                                structure_id=batch.items[0]["structure_id"], model=op.method,
                                protocol=protocol, metrics=metrics, source=source,
                                input_structure_id=structure.id if structure else None, job_id=ctx.job_id)
        ctx.lab.store.put(prediction)
        ids.append(prediction.id)
        ctx.emit("recording", {"prediction_ids": list(ids)})
    return outcome({"prediction_ids": ids, "count": len(ids)}, production="produced")


