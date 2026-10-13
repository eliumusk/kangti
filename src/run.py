"""One native Codex parent, one container, all native sessions persisted."""
import argparse
import json
import math
import re
from pathlib import Path
import socket
import subprocess
import time

import agent
from recording import index_sessions
from runtime import docker_command, install_cancellation, remove_container, restore_handlers, run_process
from settings import ROOT, load_context
from utils import file_hash, now, read_json, safe_id, write_json


def run_slug(target, selected):
    """Short, stable label used in a human-facing run directory name."""
    value = selected["id"] if selected else target
    value = re.sub(r"-(?:exploration|site)$", "", value)
    value = re.sub(r"[^A-Za-z0-9]+", "-", value).strip("-").lower()
    return value or target


def run_directories():
    """Enumerate runs and archive batches without walking scientific outputs."""
    runs = ROOT / "runs"
    if not runs.exists():
        return []
    directories = [p for p in runs.iterdir() if p.is_dir() and p.name != "archive"]
    archive = runs / "archive"
    if archive.is_dir():
        for batch in archive.iterdir():
            if batch.is_dir():
                directories.extend(p for p in batch.iterdir() if p.is_dir())
    return directories


def next_name(target, selected, label):
    day = time.strftime("%Y%m%d", time.gmtime())
    prefix = f"{day}-{run_slug(target, selected)}-{safe_id(label)}"
    used = {p.name for p in run_directories()}
    number = 1
    while f"{prefix}-{number:03d}" in used:
        number += 1
    return f"{prefix}-{number:03d}"


def run_readme(name, target, site, records_label):
    return f"""# {name}

- Target: `{target}`
- Site: `{site}`
- Start with [`summary.md`](summary.md) after completion.
- Read [`run.json`](run.json) for status and the native session index.
- Read [`prompts/`](prompts/) for the exact parent/worker prompts.
- Read [`workers/`](workers/) for task files, results and tool artifacts.
- Read [`sessions/`](sessions/) for the complete native {records_label} records.
- Read [`logs/`](logs/) for the launcher event stream and process cleanup logs.

The raw session files are retained even when a run is incomplete. `run.json`
marks unfinished turns and whether the capture is complete.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default="pdl1", choices=sorted(p.name for p in (ROOT / "targets").iterdir() if (p / "target.json").is_file()))
    parser.add_argument("--site", help="Optional target site ID (IL20 has two)")
    parser.add_argument("--workers", type=int)
    parser.add_argument("--hours", type=float, help="Optional run time limit; omitted means no limit")
    parser.add_argument("--gpus", help="Comma-separated physical GPU IDs; empty disables GPUs")
    parser.add_argument("--name", help="New run directory name; never overwrites a run")
    parser.add_argument("--label", default="explore", help="Purpose label used in the generated run name")
    parser.add_argument("--task", type=Path, help="Additional task Markdown, copied into this run")
    parser.add_argument("--main-prompt", type=Path, help="Parent prompt template override, copied into this run")
    parser.add_argument("--history", choices=("all", "none"), default="all",
                        help="Expose previous runs, or mount only the current run for independent comparisons")
    parser.add_argument("--backend", help="Agent runtime backend; only codex is supported (kimi/claude retired)")
    parser.add_argument("--index", type=Path, help="Rebuild an index after a host crash; never changes raw sessions")
    args = parser.parse_args()
    if args.index:
        folder = args.index.resolve()
        record = read_json(folder / "run.json")
        if record.get("backend", agent.NAME) != agent.NAME:
            raise RuntimeError(f"Run was captured with the retired {record['backend']!r} backend; "
                               "its raw sessions are intact but cannot be re-indexed")
        if record["status"] == "running":
            active = subprocess.run(["docker", "ps", "-q", "--filter", f"name=^{record['container']}$"],
                                    capture_output=True, text=True, check=True)
            if active.stdout.strip():
                raise RuntimeError("Run container is still active; stop it before rebuilding its final index")
            record.update(status="interrupted", finished_at=now())
        record["sessions"] = index_sessions(folder / "sessions")
        record["capture_complete"] = bool(record["sessions"]) and not any(s["incomplete"] for s in record["sessions"])
        if record["status"] == "completed" and not record["capture_complete"]:
            record["status"] = "incomplete"
        write_json(folder / "run.json", record)
        return 0
    selected = load_context(args.target, ROOT / "runs" / "_name_probe", args.site)["target"]
    name = safe_id(args.name or next_name(args.target, selected, args.label))
    work = ROOT / "runs" / name
    context = load_context(args.target, work, args.site)
    if args.backend:
        context["runtime"]["backend"] = args.backend
    agent.check_backend(context["runtime"].get("backend", agent.NAME))
    workers = args.workers if args.workers is not None else context["runtime"]["workers"]
    hours = args.hours
    if not 1 <= workers <= 16:
        parser.error("Use 1..16 concurrent workers")
    if hours is not None and (not math.isfinite(hours * 3600) or hours <= 0):
        parser.error("--hours must be finite and positive; omit it for no time limit")
    context["runtime"]["workers"] = workers
    # gpu_lease 的锁名命名空间（容器内 hostname 是容器 ID，必须由宿主机写入）。
    context["host"] = socket.gethostname()
    if args.gpus is not None:
        context["gpu_ids"] = list(dict.fromkeys(int(x) for x in args.gpus.split(",") if x.strip()))
    if any(x < 0 for x in context["gpu_ids"]):
        parser.error("GPU IDs must be nonnegative")
    task = args.task.read_text() if args.task else "探索该抗原的抗体设计，依据实际评分反馈改进后续任务提示词。"
    main_template = (args.main_prompt or ROOT / agent.MAIN_PROMPT).read_text()
    context["history_mode"] = args.history
    while True:
        try:
            work.mkdir(parents=True, exist_ok=False)
            break
        except FileExistsError:
            if args.name:
                raise
            name = safe_id(next_name(args.target, selected, args.label))
            work = ROOT / "runs" / name
            context["workspace"] = str(work)
    (work / "sessions").mkdir()
    (work / "workers").mkdir()
    (work / "prompts").mkdir()
    (work / "logs").mkdir()
    deadline = time.time() + hours * 3600 if hours is not None else None
    if deadline is not None:
        context.update(deadline_unix=deadline)
    write_json(work / "context.json", context)
    (work / "input.md").write_text(task)
    (work / "prompts/main-template.md").write_text(main_template)
    (work / "prompts/worker.md").write_text((ROOT / agent.WORKER_PROMPT).read_text())
    history = sorted(str(p) for p in run_directories() if p != work and (p / "run.json").is_file()) if args.history == "all" else []
    prompt = main_template + "\n\n" + json.dumps({
        "target": context["target"], "workers": workers,
        "workspace": str(work), "tool_command": f"python3 {ROOT}/src/tools.py",
        "context_file": str(work / "context.json"), "history_mode": args.history,
        "history_directories": history}, ensure_ascii=False, indent=2)
    if args.history == "none":
        prompt += "\n本次为独立运行，容器只挂载当前 run，历史 run 不可访问。\n"
    prompt += "\n\n本次用户任务：\n" + task + "\n"
    (work / "prompts/main.md").write_text(prompt)
    (work / "README.md").write_text(run_readme(name, args.target, context["target"]["id"], agent.RECORDS_LABEL))
    argv = agent.argv(context, work, workers)
    command, container = docker_command(ROOT, context, work, argv, agent.docker, agent.NAME)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    diff = subprocess.check_output(["git", "diff", "HEAD", "--", "src", "prompts", "targets", "config.toml"], cwd=ROOT)
    if diff:
        (work / "source.diff").write_bytes(diff)
    record = {"status": "running", "started_at": now(), "target": args.target,
              "site": context["target"]["id"], "workers": workers, "hours": hours,
              "gpus": context["gpu_ids"], "commit": commit, "container": container,
              "backend": agent.NAME, **agent.record(context),
              "history_mode": args.history,
              "prompt_sha256": {p.name: file_hash(p) for p in (work / "prompts").iterdir()},
              "source_sha256": {str(p.relative_to(ROOT)): file_hash(p) for base in ("src", "prompts", "targets")
                                for p in (ROOT / base).rglob("*") if p.is_file() and "__pycache__" not in p.parts}}
    write_json(work / "run.json", record)
    cancel, handlers = install_cancellation()
    print(work, flush=True)
    try:
        timeout = max(0, deadline - time.time()) if deadline is not None else None
        process = run_process(command, work, work / "logs", timeout, stdin=prompt,
                              cancel=cancel, stdout_name="console.jsonl")
        record.update(status=process["status"], process=process)
    except BaseException as exc:
        record.update(status="failed", error=str(exc))
        raise
    finally:
        record["container_cleanup_ok"] = remove_container(container)
        agent.finish(work)
        record["sessions"] = index_sessions(work / "sessions")
        record["capture_complete"] = bool(record["sessions"]) and not any(s["incomplete"] for s in record["sessions"])
        if record["status"] == "completed" and not record["capture_complete"]:
            record["status"] = "incomplete"
        record["task_files"] = {str(p.relative_to(work)): file_hash(p) for p in (work / "workers").rglob("task*.md")}
        record["finished_at"] = now()
        write_json(work / "run.json", record)
        restore_handlers(handlers)
    print(json.dumps({"run": str(work), "status": record["status"], "sessions": len(record["sessions"]),
                      "container_cleanup_ok": record["container_cleanup_ok"]}))
    return 0 if record["status"] == "completed" and record["container_cleanup_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
