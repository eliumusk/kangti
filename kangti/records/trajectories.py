"""Index native Codex rollouts and export their observable conversation items."""
import collections
import json
from pathlib import Path

from kangti.records.inputs import file_hash
from kangti.io import read_json, write_json


def native_thread_id(path):
    """The first metadata item owns the file; forks can embed ancestor metadata."""
    with Path(path).open() as stream:
        for line in stream:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "session_meta":
                return event.get("payload", {}).get("id")
    return None


def collect_native(control, thread_id):
    control = Path(control)
    files = sorted((control / "codex-sessions").rglob("rollout-*.jsonl"))
    matched, messages, types = [], [], collections.Counter()
    malformed, compactions = [], 0
    for path in files:
        events = []
        for line_number, line in enumerate(path.read_text().splitlines(), 1):
            if not line.strip():
                continue
            try:
                events.append((line_number, json.loads(line)))
            except ValueError:
                malformed.append({"file": str(path.relative_to(control)), "line": line_number})
        owner = next((e.get("payload", {}).get("id") for _, e in events if e.get("type") == "session_meta"), None)
        if owner != thread_id:
            continue
        source = str(path.relative_to(control))
        matched.append({"path": source, "sha256": file_hash(path), "bytes": path.stat().st_size})
        for line_number, event in events:
            kind, payload = event.get("type"), event.get("payload", {})
            compactions += kind == "compacted"
            if kind != "response_item":
                continue
            item_type = payload.get("type")
            types[item_type] += 1
            row = {"source": source, "source_line": line_number, "timestamp": event.get("timestamp"),
                   "type": item_type}
            if item_type == "message":
                row.update(role=payload["role"], content=payload.get("content", []))
                if payload.get("channel"):
                    row["channel"] = payload["channel"]
            elif item_type in ("function_call", "custom_tool_call"):
                row.update(role="assistant", name=payload.get("name"), call_id=payload.get("call_id"),
                           arguments=payload.get("arguments", payload.get("input")))
            elif item_type in ("function_call_output", "custom_tool_call_output"):
                row.update(role="tool", call_id=payload.get("call_id"), content=payload.get("output"))
            else:
                # The untouched rollout retains other event types; this view is
                # expressly a conversation/tool view, not an invented transcript.
                continue
            messages.append(row)
    output = control / "conversation.jsonl"
    output.write_text("".join(json.dumps({"index": i, **row}, ensure_ascii=False) + "\n"
                              for i, row in enumerate(messages)))
    report = {"format_version": 1, "source": "codex_native_rollout", "thread_id": thread_id,
              "status": "captured" if matched and not malformed else "missing_or_incomplete",
              "files": matched, "conversation_file": output.name, "conversation_sha256": file_hash(output),
              "roles": dict(collections.Counter(m["role"] for m in messages)),
              "response_item_types": dict(types), "malformed_lines": malformed,
              "compaction_events": compactions, "raw_files_preserved": True,
              "note": "Conversation view extracts native messages and tool calls/returns; other items remain in raw files."}
    write_json(control / "trajectory-manifest.json", report)
    return report

def process_cost(path):
    """Interrupted sessions expose a cumulative native counter, not a final bill."""
    process = read_json(path)
    usage = process.get("usage", {})
    complete = bool(usage) and process.get("usage_complete", process["status"] == "completed")
    source = process.get("usage_source", "cli_turn_completed" if usage else "unavailable")
    if not usage:
        samples = []
        for raw in sorted((path.parent / "codex-sessions").rglob("*.jsonl")):
            for line in raw.read_text().splitlines():
                try:
                    event = json.loads(line)
                except ValueError:
                    continue  # Interrupted tail; trajectory audit reports damage.
                payload = event.get("payload", {})
                if event.get("type") == "event_msg" and payload.get("type") == "token_count":
                    total = (payload.get("info") or {}).get("total_token_usage")
                    if total:
                        samples.append((event.get("timestamp", ""), total))
        if samples:
            # Counters are cumulative: summing token_count events double-counts.
            usage = max(samples, key=lambda item: item[0])[1]
            usage = {k: v for k, v in usage.items() if k != "total_tokens" and type(v) is int}
            source = "last_native_token_count"
    return {"elapsed_seconds": process.get("elapsed_seconds"), "usage": usage,
            "usage_complete": complete, "usage_source": source}
