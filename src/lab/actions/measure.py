"""Supplementary measurement publication."""

from kernel.utils import now
from ..domain import Measurement, new_id
from ..runtime.results import outcome


def run(ctx, _op, request):
    ids = []
    for candidate, structure in ctx.lab.resolve(request["refs"], allow_prediction=True):
        native, source = ctx.call("esmfold2", {"structure": structure.path})
        measurement = Measurement(id=new_id("measure"), created_at=now(), candidate_id=candidate.id,
                                  structure_id=structure.id, method="esmfold2-base300M-distogram",
                                  values=native["summary"], source=source, job_id=ctx.job_id,
                                  definitions={"interface_contacts_p50": "residue pairs with P(distance<5A)>0.5",
                                               "contact_tm_inter": "custom function of expected distances; NOT native ipTM"})
        ctx.lab.store.put(measurement)
        ids.append(measurement.id)
        ctx.emit("recording", {"measurement_ids": list(ids)})
    if not ids:
        raise ValueError("measure needs input objects")
    return outcome({"measurement_ids": ids, "count": len(ids)}, production="produced")
