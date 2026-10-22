"""Budget: how much the loop may still spend, and on what.

Why separated: stopping is a safety property, not a strategy, so the quota
split and the exhaustion checks live next to each other while the policy
only reads a JSON summary. GPU seconds are accounted from the step records
the tools already write (`call.json` / `step.json`), never from wall-clock
guesses; only GPU tools count.
"""
from pathlib import Path

from utils import read_json

SCHEMA_VERSION = 1

# The smallest reward call worth starting: one candidate through Stage I
# plus the teardown slack tools.py reserves before its deadline.
MIN_PANEL_SECONDS = 1500

GPU_TOOLS = frozenset({"predict", "reward", "doctor",
                       "boltzgen", "bindcraft2", "rfantibody", "iggm"})


def allocate(remaining, quota):
    """Split `remaining` candidates over exploit/explore/control by quota.

    Largest-remainder rounding keeps the parts summing exactly to what is
    left; with less than three candidates the biggest shares win the floor.
    """
    parts = {"exploit": 0.7, "explore": 0.2, "control": 0.1}
    for name in parts:
        if quota and name in quota:
            parts[name] = quota[name]
    if remaining <= 0:
        return {name: 0 for name in parts}
    total = sum(parts.values()) or 1.0
    raw = {name: remaining * parts[name] / total for name in parts}
    allocation = {name: int(raw[name]) for name in parts}
    leftover = remaining - sum(allocation.values())
    by_remainder = sorted(parts, key=lambda name: raw[name] - allocation[name], reverse=True)
    for name in by_remainder[:leftover]:
        allocation[name] += 1
    return allocation


def gpu_seconds(directory):
    """Sum elapsed seconds of GPU tool steps recorded under a run directory."""
    total = 0.0
    for record_name in ("call.json", "step.json"):
        for path in Path(directory).rglob(record_name):
            try:
                record = read_json(path)
            except ValueError:
                continue
            if record.get("tool") not in GPU_TOOLS:
                continue
            process = record.get("process") or {}
            elapsed = process.get("elapsed_seconds", record.get("elapsed_seconds"))
            if isinstance(elapsed, (int, float)) and not isinstance(elapsed, bool):
                total += elapsed
    return round(total, 3)


def make_budget(candidates_limit, candidates_used, wall_limit_seconds, gpu_limit_seconds,
                gpu_used_seconds, quota=None):
    """The budget document a policy sees; every dimension is plain JSON."""
    wall_remaining = None if wall_limit_seconds is None else max(0.0, wall_limit_seconds)
    gpu_remaining = None if gpu_limit_seconds is None else max(0.0, gpu_limit_seconds - gpu_used_seconds)
    return {"schema_version": SCHEMA_VERSION,
            "candidates": {"limit": candidates_limit, "used": candidates_used,
                           "remaining": max(0, (candidates_limit or 0) - candidates_used)},
            "wall_seconds": {"limit": wall_limit_seconds, "remaining": wall_remaining},
            "gpu_seconds": {"limit": gpu_limit_seconds, "used": round(gpu_used_seconds or 0.0, 3),
                            "remaining": gpu_remaining},
            "quota": dict(quota or {})}


def stop_reason(budget):
    """Why the loop must stop now, or None while there is room for one panel."""
    if budget["candidates"]["remaining"] <= 0:
        return "candidates"
    wall = budget["wall_seconds"]["remaining"]
    if wall is not None and wall < MIN_PANEL_SECONDS:
        return "wall_clock"
    gpu = budget["gpu_seconds"]["remaining"]
    if gpu is not None and gpu < MIN_PANEL_SECONDS:
        return "gpu_seconds"
    return None
