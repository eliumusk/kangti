"""Resolve independent configuration fragments and preserve source provenance."""
import hashlib
from pathlib import Path

from kangti.io import inside, read_json, safe_id


def load_config(root, path):
    root = Path(root).resolve()
    path = Path(path)
    path = (path if path.is_absolute() else root / path).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Configuration must be inside the project")
    sources, visited = [], set()
    def resolve(path, stack):
        if path in stack:
            raise ValueError("Cyclic configuration includes")
        data = read_json(path)
        if not isinstance(data, dict):
            raise ValueError("Configuration must be an object")
        includes = data.pop("includes", [])
        if not isinstance(includes, list) or any(not isinstance(p, str) for p in includes):
            raise ValueError("includes must be an array of project-relative paths")
        result = {}
        for entry in includes:
            fragment = resolve(inside(root, entry), stack | {path})
            conflict = result.keys() & fragment.keys()
            if conflict:
                raise ValueError(f"Conflicting configuration fragments: {sorted(conflict)}")
            result.update(fragment)
        result.update(data)
        if path not in visited:
            sources.append({"path": str(path.relative_to(root)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
            visited.add(path)
        return result
    return resolve(path, set()), sources


def validate_config(cfg):
    for name in ("rounds", "max_parallel", "tasks_per_round", "candidate_count", "timeout_seconds", "budget_seconds"):
        if type(cfg.get(name)) is not int or cfg[name] < 1:
            raise ValueError(f"{name} must be a positive integer")
    safe_id(cfg["name"])
    if not cfg.get("targets"):
        raise ValueError("At least one target is required")
    ids = [safe_id(t["id"]) for t in cfg["targets"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate target IDs")
    minimum = cfg.get("minimum_tasks_per_target", 0)
    if type(minimum) is not int or minimum < 0 or minimum * len(ids) > cfg["tasks_per_round"]:
        raise ValueError("Target coverage must fit inside tasks_per_round")
    for x in cfg.get("gpu_ids", []):
        if type(x) is not int or x < 0:
            raise ValueError("GPU IDs must be nonnegative integers")
    evaluator = cfg.get("evaluator", [])
    if not isinstance(evaluator, list) or any(not isinstance(s, str) for s in evaluator):
        raise ValueError("evaluator must be an argv array")
    if cfg.get("execution_backend", "native") not in ("native", "docker"):
        raise ValueError("execution_backend must be native or docker")
    disabled = cfg.get("codex_disabled_features", [])
    if not isinstance(disabled, list) or any(not isinstance(f, str) or not f.strip() for f in disabled):
        raise ValueError("codex_disabled_features must be an array of feature names")
    if cfg.get("capture_native_sessions") and cfg.get("execution_backend") != "docker":
        raise ValueError("Native session capture requires Docker in this implementation")
    if cfg.get("exploration"):
        if cfg.get("execution_backend") != "docker" or not cfg.get("toolbox") or not cfg.get("reward_lock"):
            raise ValueError("Autonomous exploration requires Docker, callable tools and a frozen Reward")
        for key in ("max_gpu_calls_per_task", "memory_limit"):
            if type(cfg["exploration"].get(key)) is not int or cfg["exploration"][key] < 1:
                raise ValueError(f"Exploration {key} must be positive")
    if cfg.get("pipeline_search"):
        raise ValueError("Legacy pipeline_search is retired; use its archived source or autonomous exploration")
    for key in ("planner_timeout_seconds", "evaluation_timeout_seconds"):
        if key in cfg and (type(cfg[key]) is not int or cfg[key] < 1):
            raise ValueError(f"{key} must be a positive integer")
    if cfg.get("exploration"):
        reserve = cfg["exploration"].get("submission_reserve_seconds", 0)
        if type(reserve) is not int or not 0 <= reserve < cfg["timeout_seconds"]:
            raise ValueError("Submission reserve must fit inside the worker budget")


def load_campaign_config(root, path):
    """Resolve campaign components once; preserve every source in its snapshot."""
    root = Path(root).resolve()
    cfg, sources = load_config(root, path)
    for field, key in (("calculator_config", "calculator"), ("toolbox_config", "toolbox"),
                       ("reward_lock_file", "reward_lock")):
        if cfg.get(field):
            source = inside(root, cfg[field])
            cfg[key] = read_json(source)
            sources.append({"path": str(source.relative_to(root)),
                            "sha256": hashlib.sha256(source.read_bytes()).hexdigest()})
    validate_config(cfg)
    if cfg.get("toolbox"):
        from kangti.tools.registry import catalog
        if not isinstance(cfg["toolbox"].get("description", {}), dict):
            raise ValueError("Toolbox description must be an object")
        cfg["toolbox"]["description"] = {**cfg["toolbox"].get("description", {}), "available": catalog()}
    return cfg, sources
