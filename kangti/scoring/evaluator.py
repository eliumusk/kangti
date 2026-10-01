"""Independent evaluator invocation and immutable submission snapshots."""
from kangti.io import digest, inside, read_json, write_json
from kangti.runtime.process import run_process
from kangti.scoring.rules import evaluate


def evaluate_submission(root, cfg, reward, work, candidate_path, target, control, timeout, env, cancel):
    candidates = read_json(inside(work, candidate_path))
    if not isinstance(candidates, list):
        raise ValueError("Candidates file must contain a JSON array")
    control.mkdir()
    write_json(control / "candidates.json", candidates)
    request = {"target": target, "candidates": candidates, "reward": reward,
               "expected_count": cfg["candidate_count"], "workspace": str(work)}
    if cfg.get("calculator"):
        request["calculator"] = cfg["calculator"]
    if cfg.get("toolbox"):
        request["toolbox"] = cfg["toolbox"]
    write_json(control / "request.json", request)
    result = {"candidate_sha256": digest(candidates), "training_eligible": False}
    if not cfg.get("evaluator"):
        return result | {"status": "awaiting_evaluator", "submitted_count": len(candidates),
                         "reason": "Independent calculator not configured; no pass rate assigned"}
    paths = {"root": str(root), "request": str(control / "request.json"),
             "output": str(control / "metrics.json")}
    argv = [part.format(**paths) for part in cfg["evaluator"]]
    process = run_process(argv, root, control, timeout, env=env, cancel=cancel)
    if process["status"] != "completed":
        raise RuntimeError(f'Evaluator {process["status"]}')
    report = evaluate(candidates, read_json(control / "metrics.json"), reward,
                      cfg["candidate_count"], target=target)
    write_json(control / "reward-report.json", report)
    threshold = cfg.get("retention_min_pass_rate")
    return result | {"status": "evaluated", "evaluation": report,
        "training_eligible": bool(cfg.get("kind") == "antibody" and threshold is not None
            and report.get("training_admission_allowed", False)
            and report["pass_rate"] is not None and report["pass_rate"] >= threshold)}
