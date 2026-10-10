"""Selectable agent backends: container argv, docker wiring and session indexing."""
from collections import Counter
import json
import os
from pathlib import Path

from recording import index_sessions as index_codex_sessions
from settings import ROOT
from utils import file_hash


def codex_argv(context, work, workers, prompt):
    runtime = context["runtime"]
    codex = ROOT / runtime["codex"]
    return [str(codex), "-a", "never", "-c", f"agents.max_concurrent_threads_per_session={workers}",
            "-c", "web_search=" + json.dumps(runtime.get("web_search", "live")),
            "exec", "--sandbox", "danger-full-access",
            "--json", "--skip-git-repo-check", "--color", "never", "--cd", str(work),
            "--enable", "multi_agent", "--model", runtime["model"],
            "--output-last-message", str(work / "summary.md"), "-"]


def kimi_argv(context, work, workers, prompt):
    kimi = context["runtime"]["kimi"]
    return [str(ROOT / kimi["bin"]), "-p", prompt,
            "--output-format", "stream-json", "-m", kimi["model"]]


def codex_docker(command, mount, environment, work):
    home = "/home/codex"
    uid, gid = os.getuid(), os.getgid()
    command.extend(["--tmpfs", f"{home}:rw,nosuid,nodev,size=512m,uid={uid},gid={gid}",
                    "--tmpfs", f"{home}/.codex:rw,nosuid,nodev,size=512m,uid={uid},gid={gid}"])
    environment.update(HOME=home, CODEX_HOME=f"{home}/.codex")
    mount(work / "sessions", f"{home}/.codex/sessions", writable=True)
    auth = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
    mount(auth / "auth.json", "/run/codex-auth.json")
    mount(auth / "config.toml", "/run/codex-config.toml")
    return ('ln -s /run/codex-auth.json "$CODEX_HOME/auth.json" && '
            'ln -s /run/codex-config.toml "$CODEX_HOME/config.toml" && exec "$@"')


def kimi_docker(command, mount, environment, work):
    home = "/home/kimi"
    data = f"{home}/.kimi-code"
    uid, gid = os.getuid(), os.getgid()
    command.extend(["--tmpfs", f"{home}:rw,nosuid,nodev,size=512m,uid={uid},gid={gid}",
                    "--tmpfs", f"{data}:rw,nosuid,nodev,size=512m,uid={uid},gid={gid}"])
    environment.update(HOME=home, KIMI_CODE_HOME=data)
    mount(work / "sessions", f"{data}/sessions", writable=True)
    host = Path(os.environ.get("KIMI_CODE_HOME", str(Path.home() / ".kimi-code"))).expanduser()
    mount(host / "config.toml", "/run/kimi-config.toml")
    mount(host / "credentials", "/run/kimi-credentials")
    # Kimi persists refreshed OAuth tokens next to its config, so copy both into
    # the writable tmpfs; the host copies stay read-only and are never modified.
    return ('cp /run/kimi-config.toml "$KIMI_CODE_HOME/config.toml" && '
            'cp -r /run/kimi-credentials "$KIMI_CODE_HOME/credentials" && exec "$@"')


def codex_record(context):
    runtime = context["runtime"]
    return {"model": runtime["model"], "codex_version": runtime["codex_version"]}


def kimi_record(context):
    kimi = context["runtime"]["kimi"]
    return {"model": kimi["model"], "kimi_version": kimi["version"]}


def codex_finish(work):
    pass  # --output-last-message already writes summary.md


def kimi_finish(work):
    summary = Path(work) / "summary.md"
    if summary.exists():
        return  # never overwrite a summary the agent wrote itself
    text = last_assistant_text(Path(work) / "logs" / "console.jsonl")
    if text:
        summary.write_text(text + "\n")


def last_assistant_text(path):
    """Last Assistant text message in a stream-json console log, if any."""
    text = None
    if not Path(path).is_file():
        return None
    with Path(path).open("rb") as stream:
        for line in stream:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("role") == "assistant" and isinstance(event.get("content"), str) and event["content"].strip():
                text = event["content"]
    return text


def index_kimi_sessions(directory):
    # Observed on 2.1.1 headless runs (kimi -p): every turn of both the main
    # agent and subagents ends with prompt.completed (preceded by
    # agent.turn.ended / turn.ended), and tool.call pairs with tool.result via
    # toolCallId. Cancelled or interrupted wires lack the closing event;
    # malformed lines are kept and mark the record incomplete. Wires written by
    # the older interactive protocol have no closing events and are likewise
    # reported incomplete; the launcher only produces headless wires.
    records = []
    for path in sorted(Path(directory).rglob("wire.jsonl")):
        # .../<workDirKey>/<sessionId>/agents/<agent>/wire.jsonl
        agent, session = path.parent.name, path.parent.parent.parent.name
        malformed = []
        calls, outputs = Counter(), Counter()
        prompts, completed, compactions = 0, 0, 0
        with path.open("rb") as stream:
            for number, line in enumerate(stream, 1):
                try:
                    event = json.loads(line)
                except ValueError:
                    malformed.append(number)
                    continue
                kind = event.get("type")
                if kind == "turn.prompt":
                    prompts += 1
                elif kind == "prompt.completed":
                    completed += 1
                elif kind == "context.apply_compaction":
                    compactions += 1
                elif kind == "context.append_loop_event":
                    loop = event.get("event", {})
                    if loop.get("type") == "tool.call":
                        calls[loop["toolCallId"]] += 1
                    elif loop.get("type") == "tool.result":
                        outputs[loop["toolCallId"]] += 1
        incomplete = bool(malformed) or calls != outputs or not completed or prompts != completed
        records.append({"id": session, "agent": agent,
            "parent": None if agent == "main" else "main",
            "file": str(path.relative_to(directory)), "sha256": file_hash(path),
            "bytes": path.stat().st_size, "malformed_lines": malformed,
            "calls": sum(calls.values()), "outputs": sum(outputs.values()),
            "unmatched_calls": list((calls - outputs).elements()),
            "unmatched_outputs": list((outputs - calls).elements()),
            "turns_started": prompts, "turns_completed": completed,
            "compactions": compactions, "incomplete": incomplete})
    agents = {(r["id"], r["agent"]) for r in records}
    for record in records:
        record["parent_missing"] = bool(record["parent"] and (record["id"], record["parent"]) not in agents)
        record["incomplete"] |= record["parent_missing"]
    return records


def get_backend(name):
    backends = {
        "codex": {"name": "codex", "argv": codex_argv, "docker": codex_docker,
                  "record": codex_record, "finish": codex_finish,
                  "index_sessions": index_codex_sessions,
                  "main_prompt": "prompts/main.md", "worker_prompt": "prompts/worker.md",
                  "records_label": "Codex"},
        "kimi": {"name": "kimi", "argv": kimi_argv, "docker": kimi_docker,
                 "record": kimi_record, "finish": kimi_finish,
                 "index_sessions": index_kimi_sessions,
                 "main_prompt": "prompts/kimi/main.md", "worker_prompt": "prompts/kimi/worker.md",
                 "records_label": "Kimi Code"},
    }
    if name not in backends:
        raise ValueError(f"Unknown backend: {name}; choose from {sorted(backends)}")
    return backends[name]
