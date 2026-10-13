"""Selectable agent backends: container argv, docker wiring and session indexing."""
from collections import Counter
import json
import os
from pathlib import Path

from recording import index_sessions as index_codex_sessions
from settings import ROOT
from utils import file_hash, iter_jsonl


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


def claude_argv(context, work, workers, prompt):
    claude = context["runtime"]["claude"]
    # stream-json 要求 --verbose；并发由主智能体内部 Task 子智能体决定，无 CLI 开关。
    return [str(ROOT / claude["bin"]), "-p", prompt,
            "--output-format", "stream-json", "--verbose",
            "--model", claude["model"],
            "--dangerously-skip-permissions"]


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


def claude_docker(command, mount, environment, work):
    home = "/home/claude"
    data = f"{home}/.claude"
    uid, gid = os.getuid(), os.getgid()
    command.extend(["--tmpfs", f"{home}:rw,nosuid,nodev,size=512m,uid={uid},gid={gid}",
                    "--tmpfs", f"{data}:rw,nosuid,nodev,size=512m,uid={uid},gid={gid}"])
    environment.update(HOME=home)
    # Claude Code 把会话转写写到 ~/.claude/projects/<cwd-slug>/<session>.jsonl，
    # 整个 projects 目录挂到 run 的 sessions/ 下收集。
    mount(work / "sessions", f"{data}/projects", writable=True)
    host = Path(os.environ.get("CLAUDE_CONFIG_DIR", str(Path.home() / ".claude"))).expanduser()
    steps = []
    settings = host / "settings.json"
    if settings.exists():
        mount(settings, "/run/claude-settings.json")
        steps.append('cp /run/claude-settings.json "$HOME/.claude/settings.json"')
    credentials = host / ".credentials.json"
    if credentials.exists():
        # OAuth 凭证刷新时会回写，拷进可写 tmpfs；宿主副本保持只读。
        mount(credentials, "/run/claude-credentials.json")
        steps.append('cp /run/claude-credentials.json "$HOME/.claude/.credentials.json"')
    return " && ".join(steps + ['exec "$@"'])


def codex_record(context):
    runtime = context["runtime"]
    return {"model": runtime["model"], "codex_version": runtime["codex_version"]}


def kimi_record(context):
    kimi = context["runtime"]["kimi"]
    return {"model": kimi["model"], "kimi_version": kimi["version"]}


def claude_record(context):
    claude = context["runtime"]["claude"]
    return {"model": claude["model"], "claude_version": claude["version"]}


def codex_finish(work):
    pass  # --output-last-message already writes summary.md


def finish_summary(work, extract):
    summary = Path(work) / "summary.md"
    if summary.exists():
        return  # never overwrite a summary the agent wrote itself
    text = extract(Path(work) / "logs" / "console.jsonl")
    if text:
        summary.write_text(text + "\n")


def kimi_finish(work):
    finish_summary(work, last_assistant_text)


def claude_finish(work):
    finish_summary(work, claude_last_text)


def last_console_text(path, extract):
    """Last non-empty assistant text in a stream-json console log, if any."""
    text = None
    if not Path(path).is_file():
        return None
    for _, event in iter_jsonl(path):
        if event is None:
            continue
        value = extract(event)
        if value:
            text = value
    return text


def claude_last_text(path):
    def extract(event):
        value = None
        if event.get("type") != "assistant":
            return None
        for block in event.get("message", {}).get("content", []):
            if isinstance(block, dict) and block.get("type") == "text" and block.get("text", "").strip():
                value = block["text"]
        return value
    return last_console_text(path, extract)


def last_assistant_text(path):
    def extract(event):
        if event.get("role") == "assistant" and isinstance(event.get("content"), str) and event["content"].strip():
            return event["content"]
        return None
    return last_console_text(path, extract)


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
        for number, event in iter_jsonl(path):
            if event is None:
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


def index_claude_sessions(directory):
    # Claude Code 转写（projects/<slug>/<session>.jsonl）每行一条事件，Task 子智能体
    # 的消息以 isSidechain=true 交错在主会话文件里，不单独拆记录——文件本身即是
    # 完整轨迹证据。完整性只校验 JSON 可解析且至少有一条 assistant 输出。
    records = []
    for path in sorted(Path(directory).rglob("*.jsonl")):
        malformed = []
        entries, assistants, sidechains = 0, 0, 0
        for number, event in iter_jsonl(path):
            if event is None:
                malformed.append(number)
                continue
            entries += 1
            if event.get("isSidechain"):
                sidechains += 1
            if event.get("type") == "assistant":
                assistants += 1
        records.append({"id": path.stem, "agent": "main", "parent": None,
            "file": str(path.relative_to(directory)), "sha256": file_hash(path),
            "bytes": path.stat().st_size, "malformed_lines": malformed,
            "entries": entries, "assistant_entries": assistants,
            "sidechain_entries": sidechains,
            "incomplete": bool(malformed) or not assistants})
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
        "claude": {"name": "claude", "argv": claude_argv, "docker": claude_docker,
                   "record": claude_record, "finish": claude_finish,
                   "index_sessions": index_claude_sessions,
                   "main_prompt": "prompts/claude/main.md", "worker_prompt": "prompts/claude/worker.md",
                   "records_label": "Claude Code"},
    }
    if name not in backends:
        raise ValueError(f"Unknown backend: {name}; choose from {sorted(backends)}")
    return backends[name]
