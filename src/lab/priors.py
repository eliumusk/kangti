"""Read-only target prior cards: what worked and what died on this target.

Experience sedimentation as a pure projection. Every eligible experiment journal
for a target is distilled into one compact card — dominant failure axes, per-route
outcomes, the experiment-level hypothesis/conclusion ledger — that the next
agent reads at campaign start. Delete the card and it rebuilds from journals;
nothing here is a second fact source.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path

from settings import ROOT

from .lab import Lab

# Route labels for the dominant tool of an experiment. The mapping is about
# *what kind of intervention* the tools performed, not the tool name itself.
ROUTE_LABELS = {
    "perturb": "pose-enumeration",
    "sample": "sequence-resampling",
    "boltzgen": "generator: boltzgen",
    "rfantibody": "generator: rfantibody",
    "iggm": "generator: iggm",
    "germinal": "generator: germinal (iterative)",
    "design": "structure-building",
    "chai": "orthogonal-prediction",
    "predict": "prediction-triage",
}


@dataclass(frozen=True)
class RouteOutcome:
    route: str
    candidates: int
    passes: int
    experiments: int

    @property
    def pass_rate(self) -> float | None:
        return round(self.passes / self.candidates, 4) if self.candidates else None


def campaign_roots(target: str, history_roots, current_roots=()) -> list[Path]:
    """Experiments for one target, identified by lab.json rather than directory names."""
    current = {Path(path).resolve() for path in current_roots}
    found = []
    for history_root in history_roots:
        root = Path(history_root)
        if not root.is_dir():
            continue
        candidates = [path for path in root.iterdir()
                      if path.is_dir() and path.name != "archive"]
        archive = root / "archive"
        if archive.is_dir():
            for bucket in archive.iterdir():
                if bucket.is_dir() and bucket.name != "studies":
                    candidates.extend(path for path in bucket.iterdir() if path.is_dir())
        for path in candidates:
            config = path / "lab.json"
            journal = path / "journal.jsonl"
            if (not config.is_file() or not journal.is_file() or journal.stat().st_size == 0
                    or path.resolve() in current):
                continue
            campaign = json.loads(config.read_text(encoding="utf-8"))["campaign"]
            if (campaign.get("target") == target
                    and campaign.get("kind", "experiment") == "experiment"):
                found.append(path)
    return sorted(set(found))


def _experiment_ledger(lab: Lab) -> list[dict]:
    """Per-experiment: hypothesis, status, candidates, passes, dominant route."""
    ledger = []
    for experiment in lab.memory.experiments_for():
        candidates = lab.memory.candidates_for(experiment.id)
        passes = sum(
            1 for candidate in candidates
            for evaluation in lab.memory.evaluations_for(
                experiment_id=experiment.id, candidate_id=candidate.id)
            if evaluation.status == "completed" and evaluation.verdict == "pass")
        tools = Counter(
            run.tool for run in lab.memory.tool_runs_for(experiment_id=experiment.id)
            if run.status == "completed")
        route = _dominant_route(tools)
        ledger.append({
            "hypothesis": experiment.hypothesis,
            "status": experiment.status,
            "route": route,
            "candidates": len(candidates),
            "passes": passes,
            "conclusion": experiment.conclusion,
        })
    return ledger


def _dominant_route(tools: Counter) -> str:
    """The intervention label for one experiment, from its completed tools."""
    generators = [tool for tool in tools if tool in
                  ("boltzgen", "rfantibody", "iggm", "germinal")]
    if generators:
        return ROUTE_LABELS[max(generators, key=lambda g: tools[g])]
    for tool, count in tools.most_common():
        if tool in ROUTE_LABELS:
            return ROUTE_LABELS[tool]
    return "baseline/control" if not tools else "mixed"


def _failure_axes(lab: Lab) -> Counter:
    axes = Counter()
    for evaluation in lab.memory.evaluations.values():
        if evaluation.status == "completed" and evaluation.verdict != "pass":
            for rule in evaluation.failed_rules:
                axes[rule] += 1
    return axes


def prior_card(target: str, *, history_roots=None, current_roots=()) -> dict:
    """Project the eligible experiments of one target into a distilled prior card."""
    history_roots = [Path(item) for item in (history_roots or [ROOT / "runs"])]
    roots = campaign_roots(target, history_roots, current_roots)

    campaigns, routes = [], {}
    total = {"evaluated": 0, "passes": 0, "candidates": 0}
    axes = Counter()
    ledger = []
    for root in roots:
        lab = Lab.open(root)
        candidates = lab.memory.candidates.values()
        evaluated = sum(1 for e in lab.memory.evaluations.values()
                        if e.status == "completed")
        passes = sum(1 for e in lab.memory.evaluations.values()
                     if e.status == "completed" and e.verdict == "pass")
        campaigns.append({
            "campaign": root.name,
            "evaluated": evaluated,
            "passes": passes,
        })
        total["evaluated"] += evaluated
        total["passes"] += passes
        total["candidates"] += len(candidates)
        axes += _failure_axes(lab)
        experiments = _experiment_ledger(lab)
        ledger.extend(experiments)
        for entry in experiments:
            route = routes.setdefault(entry["route"], {
                "candidates": 0, "experiments": 0,
                "confirmed": 0, "falsified": 0})
            route["candidates"] += entry["candidates"]
            route["experiments"] += 1
            if entry["passes"] > 0:
                route["confirmed"] += 1
            elif entry["conclusion"]:
                # A completed experiment with a conclusion and no pass is a
                # falsification record, not empty effort. This is the signal
                # a flock should share; a pass leaderboard pulls every agent
                # into the same basin.
                route["falsified"] += 1

    route_table = []
    for route, data in sorted(routes.items()):
        route_table.append({
            "route": route,
            "productive": data["confirmed"] > 0,
            **data,
        })

    return {
        "target": target,
        "campaigns": len(roots),
        "sources": [str(root) for root in roots],
        "evaluated": total["evaluated"],
        "candidates": total["candidates"],
        "passes": total["passes"],
        "pass_rate": round(total["passes"] / total["evaluated"], 4)
                     if total["evaluated"] else None,
        "failure_axes": dict(axes.most_common(6)),
        "routes": route_table,
        "experiments": ledger,
    }


def render_card(card: dict, *, hypothesis_limit: int = 90,
                experiments_limit: int = 12) -> str:
    """Markdown rendering for prompts and human reading."""
    lines = [f"### {card['target']} 靶点先验卡"
             f"（{card['campaigns']} 个历史 campaign 蒸馏）", ""]
    lines.append(f"- 评估 {card['evaluated']} 次 / pass {card['passes']} 个"
                 f"（通过率 {card['pass_rate'] or 0:.1%}）")
    axes = ", ".join(f"{k}×{v}" for k, v in list(card["failure_axes"].items())[:3])
    lines.append(f"- 主失败轴: {axes or '—'}")
    lines.append("")
    lines.append("**路线结果**（确认 = 至少一个 pass；证伪 = 有结论且零 pass）：")
    for entry in card["routes"]:
        mark = "✓" if entry["productive"] else "✗"
        lines.append(f"- {mark} {entry['route']}: {entry['candidates']} 候选"
                     f"（{entry.get('confirmed', 0)} 确认 / "
                     f"{entry.get('falsified', 0)} 证伪）")
    lines.append("")
    lines.append("**实验台账**（近期，结论详情读各 campaign journal）：")
    for entry in card["experiments"][-experiments_limit:]:
        hypothesis = entry["hypothesis"][:hypothesis_limit]
        mark = {"completed": "完", "abandoned": "弃", "running": "跑"}[entry["status"]]
        lines.append(f"- [{mark}] ({entry['route']}) {hypothesis}"
                     f"… → {entry['passes']}/{entry['candidates']} pass")
    return "\n".join(lines)
