"""One exploration episode: launch `src/run.py`, then read back what it produced.

An episode *is* an ordinary kangti run, so a driver's probes stay auditable by the
same scripts as everything else, and nothing here ever writes into a run directory:
`runs/` stays append-only evidence. `run.py` is spawned rather than imported
because it reserves the run directory, installs signal handlers and owns its own
container cleanup.
"""
from dataclasses import replace
from datetime import datetime
from pathlib import Path

from runtime import run_process
from utils import read_json

from env.types import Observation


# The episode fields that become `src/run.py` flags. One list, so a new flag cannot
# reach one caller and silently miss another.
COMMAND_KEYS = ("name", "target", "site", "workers", "gpus", "hours", "label", "task",
                "main_prompt", "history")
# The launcher stops the container at `--hours`; the episode budget gives the run
# room to write its record and clean up (the same slack `fleet.py` allows).
CLEANUP_SECONDS = 900


def _seconds(started, finished):
    if not started or not finished:
        return 0.0
    try:
        return round((datetime.fromisoformat(finished) - datetime.fromisoformat(started)).total_seconds(), 3)
    except ValueError:
        return 0.0


def reward_totals(directory):
    """Candidate tally over every reward panel the run's workers produced.

    Counting follows `fleet.summarize` exactly -- a panel a call is still extending is
    skipped rather than counted short, and a repeated sequence counts once -- so an
    episode's numbers and the batch table can never disagree about the same run.
    """
    totals = {"submitted": 0, "evaluated": 0, "passed": 0, "unfinished": 0,
              "failed_rules": {}, "short_circuit": {}}
    seen = set()
    for path in sorted((Path(directory) / "workers").rglob("reward-report.json")):
        report = read_json(path)
        if report.get("measurement_complete") is False or "candidates" not in report:
            totals["unfinished"] += 1
            continue
        for rule, count in (report.get("failed_rule_counts") or {}).items():
            totals["failed_rules"][rule] = totals["failed_rules"].get(rule, 0) + count
        for stage, count in (report.get("short_circuit_counts") or {}).items():
            totals["short_circuit"][stage] = totals["short_circuit"].get(stage, 0) + count
        for candidate in report["candidates"]:
            key = candidate.get("sequence") or candidate["id"]
            if key in seen:
                continue
            seen.add(key)
            totals["submitted"] += 1
            totals["evaluated"] += candidate["status"] != "incomplete"
            totals["passed"] += candidate["status"] == "pass"
    return totals


def read_episode(directory, record=None):
    """An episode's Observation, from what the launcher and the tools already wrote.

    A directory without `run.json` is reported as `missing` rather than raising: a
    driver resuming a run root must be able to see that an episode never started.
    """
    directory = Path(directory)
    if record is None:
        if not (directory / "run.json").is_file():
            return Observation(episode=directory.name)
        record = read_json(directory / "run.json")
    totals = reward_totals(directory)
    return Observation(
        episode=directory.name, target=record.get("target", ""), site=record.get("site", ""),
        status=record.get("status", "missing"), submitted=totals["submitted"],
        evaluated=totals["evaluated"], passed=totals["passed"], unfinished=totals["unfinished"],
        sessions=len(record.get("sessions") or []),
        truncated=len(record.get("truncated_sessions") or []),
        failed_rules=totals["failed_rules"], short_circuit=totals["short_circuit"],
        seconds=_seconds(record.get("started_at"), record.get("finished_at")),
        error=record.get("error") or "")


def episode_command(root, python, name, target, site, workers=None, gpus=None, hours=None,
                    label=None, task=None, main_prompt=None, history="none"):
    """The `src/run.py` argv for one episode.

    `--name` is always explicit so the driver knows the run directory before the
    episode starts; `--history none` is the default because arms must not read each
    other's answers, and an omitted option is omitted rather than sent as a default.
    """
    argv = [python, str(Path(root) / "src/run.py"), "--target", target, "--site", site,
            "--name", name, "--label", label or "rsi", "--history", history or "none"]
    for flag, value in (("--workers", workers), ("--gpus", gpus), ("--hours", hours),
                        ("--task", task), ("--main-prompt", main_prompt)):
        if value is not None:
            argv += [flag, str(value)]
    return argv


def run_episode(root, python, log_dir, entry, timeout=None):
    """Launch one resolved episode, wait for it, and read it back.

    Returns the Observation and the launcher's own process record, so a driver can
    tell "the run finished but produced nothing" from "the launch itself failed".
    """
    if timeout is None and entry.get("hours"):
        timeout = float(entry["hours"]) * 3600 + CLEANUP_SECONDS
    values = {key: entry.get(key) for key in COMMAND_KEYS}
    missing = [key for key in ("name", "target", "site") if not values.get(key)]
    if missing:
        raise ValueError("Episode is missing " + ", ".join(missing))
    argv = episode_command(root, python, **values)
    result = run_process(argv, Path(root), Path(log_dir), timeout,
                         stdout_name=f"{entry['name']}.jsonl")
    observation = read_episode(Path(root) / "runs" / entry["name"])
    if result["status"] != "completed" and not observation.error:
        observation = replace(observation, error=result.get("error") or result["status"])
    return observation, result
