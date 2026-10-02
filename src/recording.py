"""Index observable native records without rewriting or filtering raw data."""
from collections import Counter
import json
from pathlib import Path

from utils import file_hash


def index_sessions(directory):
    records = []
    for path in sorted(Path(directory).rglob("*.jsonl")):
        meta, malformed = {}, []
        calls, outputs, events = Counter(), Counter(), Counter()
        compactions = 0
        with path.open("rb") as stream:
            for number, line in enumerate(stream, 1):
                try:
                    event = json.loads(line)
                except ValueError:
                    malformed.append(number)
                    continue
                payload = event.get("payload", {})
                if event.get("type") == "session_meta":
                    # Forked logs may embed the parent's session_meta after their own.
                    if not meta:
                        meta = payload
                    continue
                if number - 1 < meta.get("subagent_history_start_ordinal", 0):
                    continue  # Inherited context is raw evidence, not this child's activity.
                if event.get("type") == "response_item":
                    kind = payload.get("type")
                    if kind in ("function_call", "custom_tool_call"):
                        calls[payload["call_id"]] += 1
                    elif kind in ("function_call_output", "custom_tool_call_output"):
                        outputs[payload["call_id"]] += 1
                elif event.get("type") == "event_msg":
                    events[payload.get("type")] += 1
                elif event.get("type") == "compacted":
                    compactions += 1
        incomplete = (not meta or bool(malformed) or calls != outputs or
                      events["task_started"] != events["task_complete"] or not events["task_complete"])
        records.append({"id": meta.get("id"), "session_id": meta.get("session_id"),
            "parent_thread_id": meta.get("parent_thread_id"), "agent_path": meta.get("agent_path", "/root"),
            "file": str(path.relative_to(directory)), "sha256": file_hash(path),
            "bytes": path.stat().st_size, "malformed_lines": malformed,
            "subagent_history_start_ordinal": meta.get("subagent_history_start_ordinal"),
            "calls": sum(calls.values()), "outputs": sum(outputs.values()),
            "unmatched_calls": list((calls - outputs).elements()),
            "unmatched_outputs": list((outputs - calls).elements()),
            "turns_started": events["task_started"], "turns_completed": events["task_complete"],
            "compactions": compactions, "incomplete": incomplete})
    ids = {r["id"] for r in records if r["id"]}
    for record in records:
        record["parent_missing"] = bool(record["parent_thread_id"] and record["parent_thread_id"] not in ids)
        record["incomplete"] |= record["parent_missing"]
    return records
