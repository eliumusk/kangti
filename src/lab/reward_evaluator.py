"""Bridge the fixed science Reward command into EvaluationService."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import uuid

from utils import read_json, write_json

from .evaluation import EvaluationResult


class RewardEvaluator:
    def __init__(self, lab, tools, *, max_parallel: int = 1):
        if type(max_parallel) is not int or max_parallel < 1:
            raise ValueError("max_parallel must be a positive integer")
        self.lab = lab
        self.tools = tools
        self.max_parallel = max_parallel

    @property
    def name(self) -> str:
        return f"fixed-reward[{self.lab.campaign.target}/{self.lab.campaign.site}]"

    def evaluate(self, candidates, *, experiment_id=None):
        candidates = list(candidates)
        if not candidates:
            raise ValueError("at least one candidate is required")
        candidate_ids = [candidate.id for candidate in candidates]
        if len(candidate_ids) != len(set(candidate_ids)):
            raise ValueError("candidates contain duplicate ids")

        run_id = uuid.uuid4().hex[:12]
        shards = _shards(candidates, min(self.max_parallel, len(candidates)))
        with ThreadPoolExecutor(max_workers=len(shards),
                                thread_name_prefix="reward") as executor:
            futures = [
                executor.submit(self._evaluate_shard, run_id, index, len(shards),
                                shard, experiment_id)
                for index, shard in enumerate(shards, 1)
            ]
            shard_results = [future.result() for future in futures]

        versions = {version for _, version in shard_results}
        if len(versions) != 1:
            raise ValueError(f"Reward shards disagree on reward_version: {sorted(versions)}")

        results = [result for shard, _ in shard_results for result in shard]
        by_id = {result.candidate_id: result for result in results}
        expected = set(candidate_ids)
        if len(by_id) != len(results) or set(by_id) != expected:
            raise ValueError("Reward shards do not cover each requested candidate exactly once")
        return [by_id[candidate_id] for candidate_id in candidate_ids]

    def _evaluate_shard(self, run_id, index, shard_count, candidates, experiment_id):
        request_relative, output = _artifact_paths(run_id, index, shard_count)
        request_path = self.lab.workspace.path(request_relative)
        request_relative = request_path.relative_to(self.lab.workspace.root).as_posix()
        write_json(request_path, [{
            "id": candidate.id,
            "sequence": candidate.sequence,
            "structure_file": candidate.structure_file,
        } for candidate in candidates])
        expected = {candidate.id for candidate in candidates}
        pending_count = len(candidates)
        report = None
        while True:
            tool_run = self.tools.run(
                "builtin-science", "reward",
                {"candidates": request_relative, "output": output},
                experiment_id=experiment_id,
            )
            if tool_run.status != "completed":
                raise RuntimeError(tool_run.error or tool_run.outputs.get(
                    "error", "Reward tool failed"))
            result_path = tool_run.outputs.get("result_path")
            if not isinstance(result_path, str):
                raise RuntimeError("Reward tool returned no result_path")
            report = read_json(self.lab.workspace.path(result_path))
            pending = report.get("pending_candidates") or []
            if not pending:
                break
            if len(pending) >= pending_count:
                raise RuntimeError("Reward made no progress; refusing an infinite resume loop")
            pending_count = len(pending)

        rows = report.get("candidates") or []
        by_id = {row.get("id"): row for row in rows}
        if set(by_id) != expected:
            raise ValueError("Reward report does not cover the requested candidates")
        artifacts = {"reward_report": result_path, "candidate_request": request_relative,
                     "reward_output": output, "reward_version": report.get("reward_version")}
        results = []
        for candidate in candidates:
            row = by_id[candidate.id]
            verdict = row.get("status")
            if verdict not in ("pass", "fail", "incomplete"):
                raise ValueError(f"invalid reward verdict for {candidate.id}: {verdict}")
            results.append(EvaluationResult(
                candidate_id=candidate.id,
                status="completed",
                verdict=verdict,
                failed_rules=tuple(row.get("failed_rules") or ()),
                checks=dict(row.get("checks") or {}),
                artifacts=artifacts,
            ))
        return results, report.get("reward_version")


def _shards(items, count):
    """Split items into deterministic, contiguous, near-equal shards."""
    if type(count) is not int or count < 1 or count > len(items):
        raise ValueError("shard count must be between 1 and item count")
    size, remainder = divmod(len(items), count)
    shards = []
    start = 0
    for index in range(count):
        end = start + size + (1 if index < remainder else 0)
        shards.append(items[start:end])
        start = end
    return shards


def _artifact_paths(run_id, index, shard_count):
    if shard_count == 1:
        return (f"artifacts/reward-requests/{run_id}.json",
                f"artifacts/reward-runs/{run_id}")
    suffix = f"part-{index:02d}"
    return (f"artifacts/reward-requests/{run_id}-{suffix}.json",
            f"artifacts/reward-runs/{run_id}/{suffix}")
