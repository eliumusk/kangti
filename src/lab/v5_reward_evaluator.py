"""Bind the experimental five-model Reward into the ordinary evaluation journal."""
from __future__ import annotations

import uuid

from settings import load_config, load_context
from utils import read_json, write_json

from .evaluation import EvaluationResult


class V5RewardEvaluator:
    def __init__(self, lab, *, max_workers=5, geometry_workers=8):
        if type(max_workers) is not int or max_workers < 1 or type(geometry_workers) is not int or geometry_workers < 1:
            raise ValueError("V5 worker counts must be positive integers")
        self.lab = lab
        self.max_workers = max_workers
        self.geometry_workers = geometry_workers

    @property
    def name(self):
        return f"fixed-reward-v5[{self.lab.campaign.target}/{self.lab.campaign.site}]"

    def evaluate(self, candidates, *, experiment_id=None):
        candidates = list(candidates)
        if not candidates:
            raise ValueError("at least one candidate is required")
        ids = [candidate.id for candidate in candidates]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate candidate IDs")
        from biology.v5_panel import prepare, run
        from biology.v5_predict import MODEL_PYTHON

        context = load_context(self.lab.campaign.target, self.lab.workspace.root,
                               self.lab.campaign.site)
        reward = context["reward"]
        if reward.get("config_name") != "reward_v5":
            raise ValueError("V5RewardEvaluator requires the V5 target ruleset")
        output = self.lab.workspace.path(f"artifacts/reward-v5/{uuid.uuid4().hex[:12]}")
        candidates_path = output / "inputs/candidates.json"
        write_json(candidates_path, [{"id": candidate.id, "sequence": candidate.sequence,
                                      "structure_file": candidate.structure_file}
                                     for candidate in candidates])
        source_request = output / "inputs/source-context.json"
        write_json(source_request, context | {"candidates": read_json(candidates_path),
                                              "expected_count": len(candidates)})
        request = prepare(source_request, output)
        result = run(output / "request.json", output, list(MODEL_PYTHON),
                     request["reward"]["measurement_protocol"]["af3_seeds"],
                     self.max_workers, self.geometry_workers)
        rows = result.get("candidates") or []
        by_id = {row.get("id"): row for row in rows}
        if len(by_id) != len(rows) or set(by_id) != set(ids):
            raise ValueError("V5 result does not cover every requested candidate exactly once")
        summary_path = output / "summary.json"
        artifacts = {
            "reward_report": summary_path.relative_to(self.lab.workspace.root).as_posix(),
            "reward_output": output.relative_to(self.lab.workspace.root).as_posix(),
            "candidate_request": candidates_path.relative_to(self.lab.workspace.root).as_posix(),
            "source_request": source_request.relative_to(self.lab.workspace.root).as_posix(),
            "reward_version": result["reward_version"],
            "reward_sha256": result.get("reward_sha256"),
            "errors": result.get("errors") or [],
            "prediction_provenance": result.get("prediction_provenance") or {},
        }
        answers = []
        for candidate in candidates:
            row = by_id[candidate.id]
            if row.get("status") not in ("pass", "fail", "review", "incomplete"):
                raise ValueError(f"invalid V5 verdict for {candidate.id}")
            failed_rules = sorted({name for model in row["models"]
                                   for name in model.get("seed_failure_counts", {})})
            checks = {"ensemble": {"status": row["status"],
                                   "support_models": row["support_models"],
                                   "bad_models": row["bad_models"],
                                   "incomplete_models": row["incomplete_models"],
                                   "hotspot_seed_consistency": row["hotspot_seed_consistency"]}}
            checks.update({f"model:{model['model']}": {
                "status": model["status"], "completed_seeds": model["completed_seeds"],
                "required_seeds": model["required_seeds"],
                "seed_status_counts": model["seed_status_counts"],
                "seed_failure_counts": model["seed_failure_counts"],
            } for model in row["models"]})
            answers.append(EvaluationResult(candidate_id=candidate.id, status="completed",
                                            verdict=row["status"], failed_rules=tuple(failed_rules),
                                            checks=checks, artifacts=artifacts))
        return answers


def evaluator_for(lab):
    """Keep the existing V2/V4 evaluator unchanged unless the target selects V5."""
    context = load_context(lab.campaign.target, lab.workspace.root, lab.campaign.site)
    if context["reward"].get("config_name") == "reward_v5":
        return V5RewardEvaluator(lab, max_workers=min(5, len(load_config()["gpu_ids"])))
    from .reward_evaluator import RewardEvaluator
    from .tools import ToolService, science_registry
    return RewardEvaluator(lab, ToolService(lab, science_registry()),
                           max_parallel=max(1, len(load_config()["gpu_ids"])))
