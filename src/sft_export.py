"""Export SFT samples from recorded subagent sessions (raw sessions stay read-only).

One subagent session becomes one training sample in the `{id, messages, tools}`
shape used by `docs/qwen3.5-35b-a3b.jsonl`: a system prompt, the task and any
follow-up user turns, assistant turns carrying `reasoning_content` and
`tool_calls`, and the `tool` results. The main session is never exported.

Samples are keyed by (target site, task direction) so the same problem is never
collected twice; duplicates are reported, not silently dropped. The converter
only reads `runs/` -- it writes its dataset somewhere else.
"""
import argparse
import hashlib
import json
import re
import time
from collections import Counter
from pathlib import Path

from recording import index_sessions
from settings import ROOT
from utils import iter_jsonl, read_json, write_json


# Best-effort declarations for the Codex tools seen in the trajectories. The
# harness owns the canonical schemas; anything unlisted is declared permissively
# so the sample still advertises a callable with the observed name.
TOOL_SCHEMAS = {
    "exec_command": {"type": "function", "function": {
        "name": "exec_command", "description": "Runs a command in a PTY and returns its output.",
        "parameters": {"type": "object", "properties": {
            "cmd": {"type": "string", "description": "Shell command to execute."},
            "workdir": {"type": "string"}, "yield_time_ms": {"type": "integer"},
            "max_output_tokens": {"type": "integer"}, "tty": {"type": "boolean"},
            "login": {"type": "boolean"}},
            "required": ["cmd"], "additionalProperties": False}}},
    "write_stdin": {"type": "function", "function": {
        "name": "write_stdin", "description": "Writes characters to an open exec session.",
        "parameters": {"type": "object", "properties": {
            "session_id": {"type": "integer"}, "chars": {"type": "string"},
            "yield_time_ms": {"type": "integer"}, "max_output_tokens": {"type": "integer"}},
            "required": ["session_id"], "additionalProperties": False}}},
    "apply_patch": {"type": "function", "function": {
        "name": "apply_patch", "description": "Applies a unified diff patch in the workspace.",
        "parameters": {"type": "object", "properties": {"patch": {"type": "string"}},
                       "required": ["patch"], "additionalProperties": False}}},
    "view_image": {"type": "function", "function": {
        "name": "view_image", "description": "Loads a local image for inspection.",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}},
                       "required": ["path"], "additionalProperties": False}}},
}
GENERIC_SCHEMA = {"type": "function", "function": {
    "name": None, "description": "Declared from a recorded call; schema owned by the Codex harness.",
    "parameters": {"type": "object", "properties": {}, "additionalProperties": True}}}

TASK_PATH = re.compile(r"workers/[^/\s`\"']+/task-\d+\.md")
UUID = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")


def tool_schema(name):
    if name in TOOL_SCHEMAS:
        return TOOL_SCHEMAS[name]
    schema = json.loads(json.dumps(GENERIC_SCHEMA))
    schema["function"]["name"] = name
    return schema


def _text(content):
    return "".join(part.get("text", "") for part in (content or []) if isinstance(part, dict))


def _reasoning_text(payload):
    parts = [item.get("text", "") for item in (payload.get("content") or [])
             if isinstance(item, dict) and item.get("type") == "reasoning_text"]
    if not parts:
        parts = [item.get("text", "") for item in (payload.get("summary") or []) if isinstance(item, dict)]
    return "".join(parts)


def read_session(path):
    """Return (meta, response_items) with inherited fork history excluded."""
    meta, items, start = {}, [], 0
    for number, event in iter_jsonl(path):
        if event is None:
            continue
        payload = event.get("payload", {})
        if event.get("type") == "session_meta":
            if not meta:
                meta = payload
                start = payload.get("subagent_history_start_ordinal") or 0
            continue
        if event.get("type") == "response_item" and number - 1 >= start:
            items.append(payload)
    return meta, items


def _tool_call(payload, index):
    arguments = payload.get("arguments")
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            pass
    return {"id": payload.get("call_id"), "type": "function", "index": index + 1,
            "function": {"name": payload.get("name"), "arguments": arguments}}


def build_messages(meta, items):
    """Fold raw response items into OpenAI-style chat messages."""
    messages = []
    system = meta.get("base_instructions")
    if isinstance(system, dict):
        system = system.get("text")
    if system:
        messages.append({"role": "system", "content": system})
    block = {"content": "", "reasoning": "", "tool_calls": []}

    def flush():
        nonlocal block
        if block["content"] or block["reasoning"] or block["tool_calls"]:
            messages.append({"role": "assistant", "content": block["content"],
                             "reasoning_content": block["reasoning"],
                             "tool_calls": list(block["tool_calls"])})
        block = {"content": "", "reasoning": "", "tool_calls": []}

    for payload in items:
        kind = payload.get("type")
        if kind == "message":
            role, text = payload.get("role"), _text(payload.get("content"))
            if role == "assistant":
                block["content"] += text
            else:
                flush()
                messages.append({"role": "system" if role == "developer" else (role or "user"),
                                 "content": text})
        elif kind == "reasoning":
            block["reasoning"] += _reasoning_text(payload)
        elif kind in ("function_call", "custom_tool_call"):
            block["tool_calls"].append(_tool_call(payload, len(block["tool_calls"])))
        elif kind in ("function_call_output", "custom_tool_call_output"):
            flush()
            messages.append({"role": "tool", "tool_call_id": payload.get("call_id"),
                             "content": payload.get("output", "")})
    flush()
    return messages


def direction_text(items, run_dir):
    """The subagent's opening task instruction, normalised across runs.

    Only the first task message counts: later user turns are coordinator
    follow-ups (time budgets, resource alerts) that would otherwise make every
    session look unique and defeat the one-trajectory-per-problem rule.
    """
    task = next((_text(payload.get("content")) for payload in items
                 if payload.get("type") == "message" and payload.get("role") == "user"
                 and not _text(payload.get("content")).lstrip().startswith("<environment_context>")), "")
    joined = task.replace(str(run_dir), "<RUN>")
    joined = UUID.sub("<ID>", TASK_PATH.sub("workers/<task>/task-NN.md", joined))
    return re.sub(r"\s+", " ", joined).strip()


def direction_key(site, text):
    return f"{site}:{hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]}"


def collect(runs_root, labels=None, include_truncated=False):
    """One candidate per subagent session, with its dedup key and provenance."""
    candidates, runs = [], 0
    for run_json in sorted(Path(runs_root).glob("*/run.json")):
        record = read_json(run_json)
        if labels and record.get("label") not in labels:
            continue
        runs += 1
        run_dir = run_json.parent
        for session in index_sessions(run_dir / "sessions"):
            if session.get("parent_thread_id") is None:
                continue
            meta, items = read_session(run_dir / "sessions" / session["file"])
            messages = build_messages(meta, items)
            if len(messages) < 2:
                continue
            candidates.append({
                "sample": {"id": session["id"], "messages": messages, "tools": []},
                "key": direction_key(record.get("site"), direction_text(items, run_dir)),
                "site": record.get("site"), "target": record.get("target"), "run": run_dir.name,
                "truncated": session.get("truncated", False),
                "reasoning": any(m.get("reasoning_content") for m in messages)})
    return candidates, runs


def export(runs_root, out_dir, labels=None, dedup="direction", include_truncated=False):
    candidates, runs = collect(runs_root, labels, include_truncated)
    kept, dropped, seen = [], [], {}
    for item in candidates:
        if item["truncated"] and not include_truncated:
            dropped.append({"id": item["sample"]["id"], "reason": "truncated", "run": item["run"]})
            continue
        key = item["key"] if dedup == "direction" else (item["site"] if dedup == "site" else None)
        if key is not None and key in seen:
            dropped.append({"id": item["sample"]["id"], "reason": "duplicate",
                            "key": key, "kept": seen[key], "run": item["run"]})
            continue
        if key is not None:
            seen[key] = item["sample"]["id"]
        kept.append(item)
    names = sorted({call["function"]["name"] for item in kept
                    for message in item["sample"]["messages"]
                    for call in message.get("tool_calls", [])} - {None})
    tools = [tool_schema(name) for name in names]
    for item in kept:
        item["sample"]["tools"] = tools
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "samples.jsonl").open("w") as handle:
        for item in kept:
            handle.write(json.dumps(item["sample"], ensure_ascii=False) + "\n")
    per_site = Counter(item["site"] for item in kept)
    manifest = {
        "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "runs_scanned": runs, "labels": labels, "dedup": dedup,
        "include_truncated": include_truncated, "sessions_seen": len(candidates),
        "kept": len(kept), "dropped": len(dropped),
        "dropped_truncated": sum(d["reason"] == "truncated" for d in dropped),
        "dropped_duplicate": sum(d["reason"] == "duplicate" for d in dropped),
        "with_reasoning": sum(item["reasoning"] for item in kept),
        "sites": len(per_site), "per_site": dict(sorted(per_site.items())),
        "tools": names, "samples_file": "samples.jsonl"}
    write_json(out_dir / "manifest.json", manifest)
    write_json(out_dir / "dropped.json", dropped)
    return manifest


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs", default=str(ROOT / "runs"))
    p.add_argument("--out", help="dataset directory (default dataset/sft-<date>)")
    p.add_argument("--label", action="append", help="only these run labels (repeatable)")
    p.add_argument("--dedup", choices=("direction", "site", "none"), default="direction")
    p.add_argument("--include-truncated", action="store_true")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    out = args.out or str(ROOT / "dataset" / ("sft-" + time.strftime("%Y%m%d")))
    manifest = export(args.runs, out, args.label, args.dedup, args.include_truncated)
    print(json.dumps({k: manifest[k] for k in
                      ("kept", "dropped_duplicate", "dropped_truncated", "with_reasoning", "sites")},
                     ensure_ascii=False))
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
