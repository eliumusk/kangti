"""The nanobody panel as an RSI task: `plan(config)` and `results(run_root)`.

A recipe names episodes, and one episode is one `src/run.py` launch: one target
site, a worker count, a wall-clock budget, and optionally a replacement parent
prompt (`--main-prompt`), which is how a driver searches the workflow without ever
editing `prompts/main.md`. This adapter only renders and measures; which episodes
to schedule, in what order, and whether to keep a result is the driver's business.

Recipe keys, all optional except where noted:

    run_root      where the driver keeps its own state (default: the caller's)
    label         run-name label, as in `run.py --label`
    python        interpreter that runs `src/run.py` (host interpreter, not a venv)
    sites         list of site IDs, resolved against `targets/*/target.json` now
    episodes      explicit [{target, site, name?, workers?, gpus?, hours?, ...}]
    workers/gpus/hours/history/task/main_prompt
                  episode defaults; a per-episode value wins
"""
from pathlib import Path

import run
from fleet import panel
from settings import ROOT
from utils import read_json

from env.episode import episode_command, read_episode
from env.types import Plan, Stage


# Episode defaults a recipe may set once and every episode inherits.
EPISODE_OPTIONS = ("workers", "gpus", "hours", "history", "task", "main_prompt")


def episodes(config, root=ROOT):
    """Resolve a recipe into concrete episodes, each named as the launcher would name it.

    `sites` is resolved against the panel every time it is read: antigens keep
    arriving, so a recipe names sites and lets `targets/*/target.json` decide which
    targets exist. A site that no target declares raises rather than being skipped.
    """
    label = config.get("label", "rsi")
    resolved = [dict(entry) for entry in config.get("episodes") or []]
    if config.get("sites"):
        targets = {site: target for target, site in panel(root)}
        resolved += [{"target": targets[site], "site": site} for site in config["sites"]]
    for entry in resolved:
        # `next_name` is the launcher's own naming rule (date, slug, label, index) and
        # it already skips names in use, including the archived runs.
        entry.setdefault("name", run.next_name(entry["target"], {"id": entry["site"]}, label))
        # The label belongs to the entry: an episode has to be renderable from itself.
        entry.setdefault("label", label)
        for option in EPISODE_OPTIONS:
            entry.setdefault(option, config.get(option))
        # Arms must not read each other's answers; a recipe has to ask for history.
        if entry.get("history") is None:
            entry["history"] = "none"
    return resolved


def stage(entry, config, root=ROOT):
    """One episode as a `Stage`: what a generic runner would execute, and what it leaves."""
    python = config.get("python", "python3")
    return Stage(name=entry["name"],
                 command=tuple(episode_command(root, python,
                                               **{key: entry.get(key) for key in
                                                  ("name", "target", "site", "workers", "gpus",
                                                   "hours", "label", "task", "main_prompt",
                                                   "history")})),
                 cwd=Path(root),
                 expected=(Path(root) / "runs" / entry["name"] / "run.json",))


def plan(config, root=ROOT):
    """Render a recipe into stages. No files: the launcher writes its own run record."""
    return Plan(tuple(stage(entry, config, root) for entry in episodes(config, root)))


def reconcile(state, root=ROOT):
    """Fold what is on disk back into the driver's state, and return the observations.

    The episodes are real runs, so the run record -- not the driver's state file -- is
    the truth. A driver that was killed mid-episode, or a machine that rebooted, still
    reports the right answer, and `results` never depends on the driver having stayed
    alive to write it down.
    """
    observations = []
    for entry in state.get("episodes") or []:
        observation = read_episode(Path(root) / "runs" / entry["name"])
        entry.update(status=observation.status, observation=observation.as_dict())
        observations.append(observation)
    return observations


def results(run_root, root=ROOT):
    """Every episode this run root launched, with the totals a driver compares on."""
    state = read_json(Path(run_root) / "state.json")
    observations = reconcile(state, root)
    totals = {"episodes": len(observations), "submitted": 0, "evaluated": 0, "passed": 0,
              "seconds": 0.0}
    for observation in observations:
        for key in ("submitted", "evaluated", "passed"):
            totals[key] += getattr(observation, key)
        totals["seconds"] = round(totals["seconds"] + observation.seconds, 3)
    return {"label": state.get("label"), "episodes": [item.as_dict() for item in observations],
            "totals": totals}
