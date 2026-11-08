"""Formal V4 evaluation workflow: locking, batching and publication."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack
import fcntl
import os
import time

from kernel.cancellation import Cancellation
from kernel.utils import digest, now, write_json
from ..domain import Evaluation, Prediction, Structure, new_id
from ..runtime.results import ToolFailure, outcome
from ..transparency import evaluation_response


def run(ctx, _op, request):
    selected = ctx.lab.resolve(request["refs"], structure_id=request.get("structure_id"))
    directory = ctx.lab.workspace.root / "jobs/evaluation-locks"
    directory.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        for key in sorted({digest({"candidate": c.id, "structure": s.id}) for c, s in selected}):
            handle = stack.enter_context((directory / key).open("a"))
            while True:
                if Cancellation().is_set():
                    raise InterruptedError("Evaluation cancelled while waiting for another submission")
                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    ctx.emit("waiting:evaluation")
                    time.sleep(.2)
        return _locked(ctx, request)


def _locked(ctx, request):
    selected = ctx.lab.resolve(request["refs"], structure_id=request.get("structure_id"))
    if not selected:
        raise ValueError("evaluate needs nonempty candidate selection")
    keys = {(candidate.id, structure.id): digest({"candidate": candidate.id, "structure": structure.id,
             "contract": ctx.lab.campaign.contract_sha256}) for candidate, structure in selected}
    existing = {e.source.get("evaluation_key"): e.id for e in ctx.lab.list("evaluation") if e.verdict != "incomplete"}
    resolved, pending, reused_ids = {}, [], set()
    for candidate, structure in selected:
        key = keys[candidate.id, structure.id]
        if key in existing:
            resolved[key] = existing[key]
            reused_ids.add(existing[key])
        else:
            pending.append((candidate, structure))
    groups = []
    for pair in pending:
        for group in groups:
            if len(group) < 6 and all(c.id != pair[0].id for c, _ in group):
                group.append(pair)
                break
        else:
            groups.append([pair])

    def evaluate_group(group):
        panel_key = digest([keys[c.id, s.id] for c, s in group])
        output = f"artifacts/evaluation/{panel_key}"
        candidates_path = f"artifacts/requests/{panel_key}.json"
        write_json(ctx.lab.workspace.path(candidates_path),
                   [{"id": c.id, "sequence": c.sequence, "structure_file": s.path} for c, s in group])
        native, source = ctx.call("reward", {"candidates": candidates_path, "output": output})
        while native.get("pending_candidates"):
            previous = len(native["pending_candidates"])
            native, source = ctx.call("reward", {"candidates": candidates_path, "output": output})
            if len(native.get("pending_candidates", [])) >= previous:
                raise ToolFailure("Reward made no progress", stage="reward", details=source)
        rows = native.get("candidates", [])
        by_id = {row["id"]: row for row in rows}
        if len(rows) != len(by_id) or set(by_id) != {c.id for c, _ in group}:
            raise ToolFailure("Reward did not cover the submitted panel", stage="reward")
        records = []
        for candidate, structure in group:
            row = by_id[candidate.id]
            key = keys[candidate.id, structure.id]
            predicted = row.get("prediction")
            prediction_source = {}
            if predicted:
                pid = predicted["id"]
                path, sha = ctx.lab.workspace.freeze(predicted["structure_file"])
                origin = {"tool": "evaluate.v4", "input_type": "sequence_only",
                          "prediction_cache_key": predicted["cache_key"],
                          "af3_files": predicted["artifact_provenance"]["af3_files"]}
                predicted_structure = Structure(id="struct-" + pid, created_at=now(),
                    candidate_id=candidate.id, path=path, sha256=sha, role="prediction",
                    chains=structure.chains, source=origin)
                prediction = Prediction(id=pid, created_at=now(), candidate_id=candidate.id,
                    structure_id=predicted_structure.id, model="af3",
                    protocol=ctx.lab.workspace.context()["reward"]["measurement_protocol"],
                    metrics={k: v for k, v in predicted["metrics"].items()
                             if k in {"external_plddt", "external_iptm", "external_ptm", "external_pae", "ipsae", "pdockq2"}},
                    source=origin, job_id=ctx.job_id)
                records.extend([predicted_structure, prediction])
                prediction_source = {"prediction_id": pid, "prediction_reused": predicted["reused"],
                                     "prediction_reused_from": predicted["reused_from"]}
            records.append(Evaluation(id=new_id("eval"), created_at=now(), candidate_id=candidate.id,
                structure_id=structure.id, experiment_id=request["experiment"],
                contract_sha256=ctx.lab.campaign.contract_sha256, verdict=row["status"],
                failed_rules=row.get("failed_rules", []), checks=row.get("checks", {}), job_id=ctx.job_id,
                source=source | prediction_source | {"evaluation_key": key, "evaluation_reused": False,
                                                    "reward_sha256": native.get("reward_sha256"), "ruleset": "v4"}))
        ctx.lab.store.transaction(lambda state: ([r for r in records if r.id not in state], None))
        return [r for r in records if isinstance(r, Evaluation)]

    parallel = int(os.environ.get("KANGTI_LAB_PARALLEL_EVALUATIONS", "4"))
    if not 1 <= parallel <= 32:
        raise ValueError("KANGTI_LAB_PARALLEL_EVALUATIONS must be in 1..32")
    if groups:
        with ThreadPoolExecutor(max_workers=min(parallel, len(groups))) as executor:
            futures = [executor.submit(evaluate_group, group) for group in groups]
            for future in as_completed(futures):
                for evaluation in future.result():
                    resolved[evaluation.source["evaluation_key"]] = evaluation.id
                ctx.emit("recording", {"evaluation_ids": list(resolved.values())})
    ids = [resolved[keys[c.id, s.id]] for c, s in selected]
    return outcome(evaluation_response(ctx.lab, ids, reused_ids, ctx.job_id, request["experiment"]),
                   production="produced")
