"""Index observable native records without rewriting or filtering raw data.

A session is *complete* when its last turn was closed with `task_complete`. The
main agent legitimately aborts an interim worker turn (`turn_aborted`) to send a
follow-up; that is a redirect, not a truncated tail. A session only counts as
truncated when it ends still running or on an abort with no later completion, so
the verdict tracks the tail the SFT export actually needs.

A `turn.failed` counts as a failed tail too: on 2026-10-15 the endpoint refused a
request mid-session (`reasoning_text` not passed back) and 41 of the batch's runs
ended that way with the session still open. Counting it separately keeps that
failure readable in `run.json` instead of having to grep the console log.
"""
from collections import Counter
from pathlib import Path

from utils import file_hash, iter_jsonl


TURN_STATES = {"task_started": "running", "task_complete": "completed", "turn_aborted": "aborted",
               "turn.failed": "failed"}


def index_sessions(directory):
    records = []
    for path in sorted(Path(directory).rglob("*.jsonl")):
        meta, malformed = {}, []
        calls, outputs, events = Counter(), Counter(), Counter()
        compactions = 0
        turn_state = None
        for number, event in iter_jsonl(path):
            if event is None:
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
                kind = payload.get("type")
                events[kind] += 1
                turn_state = TURN_STATES.get(kind, turn_state)
            elif event.get("type") == "compacted":
                compactions += 1
        truncated = turn_state != "completed"
        incomplete = (not meta or bool(malformed) or calls != outputs or truncated)
        records.append({"id": meta.get("id"), "session_id": meta.get("session_id"),
            "parent_thread_id": meta.get("parent_thread_id"), "agent_path": meta.get("agent_path", "/root"),
            "file": str(path.relative_to(directory)), "sha256": file_hash(path),
            "bytes": path.stat().st_size, "malformed_lines": malformed,
            "subagent_history_start_ordinal": meta.get("subagent_history_start_ordinal"),
            "calls": sum(calls.values()), "outputs": sum(outputs.values()),
            "unmatched_calls": list((calls - outputs).elements()),
            "unmatched_outputs": list((outputs - calls).elements()),
            "turns_started": events["task_started"], "turns_completed": events["task_complete"],
            "turns_aborted": events["turn_aborted"], "turns_failed": events["turn.failed"],
            "turn_state": turn_state or "none",
            "truncated": truncated, "compactions": compactions, "incomplete": incomplete})
    ids = {r["id"] for r in records if r["id"]}
    for record in records:
        record["parent_missing"] = bool(record["parent_thread_id"] and record["parent_thread_id"] not in ids)
        record["incomplete"] |= record["parent_missing"]
    return records
