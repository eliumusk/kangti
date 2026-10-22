"""The exploration agent: Codex CLI argv, container wiring and finish hook.

One backend is in force. Backend selection was once pluggable, but Kimi shares
its quota with the main session and Claude refuses biology prompts, so neither
could run a batch. Historical runs of those backends remain readable as raw
evidence; they cannot be re-indexed by this code.
"""
import json
import os
from pathlib import Path

from settings import ROOT


NAME = "codex"
RECORDS_LABEL = "Codex"
MAIN_PROMPT = "prompts/main.md"
WORKER_PROMPT = "prompts/worker.md"


def check_backend(name):
    if name and name != NAME:
        raise ValueError(f"Only the '{NAME}' backend is supported; runtime.backend is {name!r}")


def argv(context, work, workers):
    """Native multi-agent Codex; the parent prompt arrives on stdin."""
    runtime = context["runtime"]
    return [str(ROOT / runtime["codex"]), "-a", "never",
            "-c", f"agents.max_concurrent_threads_per_session={workers}",
            "-c", "web_search=" + json.dumps(runtime.get("web_search", "live")),
            "exec", "--sandbox", "danger-full-access",
            "--json", "--skip-git-repo-check", "--color", "never", "--cd", str(work),
            "--enable", "multi_agent", "--model", runtime["model"],
            "--output-last-message", str(work / "summary.md"), "-"]


def docker(command, mount, environment, work):
    """Writable Codex home in tmpfs; host credentials stay read-only under /run."""
    home = "/home/codex"
    uid, gid = os.getuid(), os.getgid()
    command.extend(["--tmpfs", f"{home}:rw,nosuid,nodev,size=512m,uid={uid},gid={gid}",
                    "--tmpfs", f"{home}/.codex:rw,nosuid,nodev,size=512m,uid={uid},gid={gid}"])
    environment.update(HOME=home, CODEX_HOME=f"{home}/.codex")
    mount(work / "sessions", f"{home}/.codex/sessions", writable=True)
    credentials = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
    mount(credentials / "auth.json", "/run/codex-auth.json")
    mount(credentials / "config.toml", "/run/codex-config.toml")
    return ('ln -s /run/codex-auth.json "$CODEX_HOME/auth.json" && '
            'ln -s /run/codex-config.toml "$CODEX_HOME/config.toml" && exec "$@"')


def record(context):
    runtime = context["runtime"]
    return {"model": runtime["model"], "codex_version": runtime["codex_version"]}


def finish(work):
    """Codex writes its own final message through --output-last-message."""
