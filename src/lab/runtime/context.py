"""Explicit context passed to one scientific action."""
from dataclasses import dataclass

from ..domain import Structure


@dataclass(frozen=True)
class ActionContext:
    lab: object
    progress: object
    call: object
    job_id: str | None = None

    def emit(self, phase, result=None):
        self.progress(phase, result)

    def source(self, request):
        ref = request.get("source")
        if ref is None or ref == "seed":
            existing = next((s for s in self.lab.list("structure") if s.source.get("campaign_seed")), None)
            if existing is None:
                batch = self.lab.register_batch(request["experiment"], "seed", [{
                    "sequence": self.lab.workspace.context()["target"]["seed_binder_sequence"],
                    "structure_file": "inputs/seed-complex.pdb"}],
                    source={"description": "Frozen campaign seed", "campaign_seed": True,
                            "contract_sha256": self.lab.campaign.contract_sha256}, role="reference")
                existing = self.lab.get(batch.items[0]["structure_id"], Structure)
            return existing.path, existing
        if ref.startswith("struct-"):
            _, structure = self.lab.resolve([ref], allow_prediction=True)[0]
            return structure.path, structure
        raise ValueError("source must be a registered structure ID or seed")

    def batch_summary(self, batch):
        return {"candidate_set_id": batch.id, "count": len(batch.items),
                "results_command": f"lab show results {batch.id}",
                "unique_candidates": len({item["candidate_id"] for item in batch.items}),
                "items": [{k: item[k] for k in ("candidate_id", "structure_id", "source_structure_id", "metrics") if k in item}
                          for item in batch.items]}
