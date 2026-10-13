import json
from pathlib import Path
import tempfile
import unittest

from backends import get_backend, index_kimi_sessions, last_assistant_text
from settings import ROOT


def wire(directory, session, agent, events, tail=b""):
    path = Path(directory) / f"wd_probe/{session}/agents/{agent}/wire.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(("\n".join(json.dumps(e) for e in events) + "\n").encode() + tail)
    return path


def turn(number, calls=1, finish=True):
    events = [{"type": "turn.prompt", "input": [{"type": "text", "text": "任务"}]}]
    for index in range(calls):
        call = f"tool_{number}_{index}"
        events.append({"type": "context.append_loop_event",
                       "event": {"type": "tool.call", "toolCallId": call, "name": "Bash"}})
        events.append({"type": "context.append_loop_event",
                       "event": {"type": "tool.result", "toolCallId": call, "result": "ok"}})
    if finish:
        events.extend([{"type": "agent.turn.ended", "turnId": number, "outcome": "done"},
                       {"type": "turn.ended", "turnId": number, "reason": "completed"},
                       {"type": "prompt.completed", "promptId": f"msg_{number}", "reason": "completed"}])
    return events


class BackendTests(unittest.TestCase):
    def test_unknown_backend_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown backend"):
            get_backend("other")

    def test_codex_argv_is_unchanged(self):
        context = {"runtime": {"codex": "assets/codex/bin/codex-0.158.0", "model": "gpt-6-astra",
                               "web_search": "live"}}
        work = ROOT / "runs/x"
        argv = get_backend("codex")["argv"](context, work, 4, "ignored")
        self.assertEqual(argv, [str(ROOT / "assets/codex/bin/codex-0.158.0"),
            "-a", "never", "-c", "agents.max_concurrent_threads_per_session=4",
            "-c", 'web_search="live"', "exec", "--sandbox", "danger-full-access",
            "--json", "--skip-git-repo-check", "--color", "never", "--cd", str(work),
            "--enable", "multi_agent", "--model", "gpt-6-astra",
            "--output-last-message", str(work / "summary.md"), "-"])

    def test_kimi_argv_passes_prompt_and_stream_json(self):
        context = {"runtime": {"kimi": {"bin": "assets/kimi/bin/kimi", "model": "kimi-code/k3"}}}
        argv = get_backend("kimi")["argv"](context, ROOT / "runs/x", 1, "任务正文")
        self.assertEqual(argv, [str(ROOT / "assets/kimi/bin/kimi"), "-p", "任务正文",
                                "--output-format", "stream-json", "-m", "kimi-code/k3"])

    def test_claude_argv_passes_prompt_and_stream_json(self):
        context = {"runtime": {"claude": {"bin": "assets/claude/bin/claude-2.1.287", "model": "opus"}}}
        argv = get_backend("claude")["argv"](context, ROOT / "runs/x", 1, "任务正文")
        self.assertEqual(argv, [str(ROOT / "assets/claude/bin/claude-2.1.287"), "-p", "任务正文",
                                "--output-format", "stream-json", "--verbose",
                                "--model", "opus", "--dangerously-skip-permissions"])

    def test_claude_index_counts_entries_sidechains_and_damage(self):
        from backends import index_claude_sessions
        with tempfile.TemporaryDirectory() as tmp:
            transcript = Path(tmp) / "slug" / "session-x.jsonl"
            transcript.parent.mkdir(parents=True)
            transcript.write_text("\n".join([
                '{"type":"user","message":{"role":"user","content":"任务"}}',
                '{"type":"assistant","message":{"content":[{"type":"text","text":"好"}]}}',
                '{"type":"assistant","isSidechain":true,"message":{"content":[{"type":"text","text":"子"}]}}',
                '{"broken']) + "\n")
            record, = index_claude_sessions(tmp)
            self.assertEqual(record["id"], "session-x")
            self.assertEqual((record["entries"], record["assistant_entries"], record["sidechain_entries"]), (3, 2, 1))
            self.assertTrue(record["incomplete"])
            self.assertEqual(record["malformed_lines"], [4])

    def test_claude_finish_writes_summary_unless_agent_wrote_one(self):
        finish = get_backend("claude")["finish"]
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "logs").mkdir()
            (work / "logs/console.jsonl").write_text("\n".join([
                '{"type":"system","subtype":"init"}',
                '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Bash"}]}}',
                '{"type":"assistant","message":{"content":[{"type":"text","text":"最终总结"}]}}']) + "\n")
            (work / "summary.md").write_text("自己写的\n")
            finish(work)
            self.assertEqual((work / "summary.md").read_text(), "自己写的\n")
            (work / "summary.md").unlink()
            finish(work)
            self.assertEqual((work / "summary.md").read_text(), "最终总结\n")

    def test_kimi_index_links_child_to_main_and_preserves_raw_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            main = wire(tmp, "session_a", "main", turn(1, calls=2))
            child = wire(tmp, "session_a", "agent-0", turn(1) + turn(2))
            raw = {p: p.read_bytes() for p in (main, child)}
            records = {(r["id"], r["agent"]): r for r in index_kimi_sessions(tmp)}
            root = records[("session_a", "main")]
            self.assertIsNone(root["parent"])
            self.assertEqual((root["calls"], root["outputs"]), (2, 2))
            self.assertFalse(root["incomplete"])
            agent = records[("session_a", "agent-0")]
            self.assertEqual(agent["parent"], "main")
            self.assertEqual((agent["turns_started"], agent["turns_completed"]), (2, 2))
            self.assertFalse(agent["parent_missing"] or agent["incomplete"])
            self.assertTrue(all(p.read_bytes() == data for p, data in raw.items()))

    def test_kimi_index_marks_damage_unfinished_turns_and_orphans(self):
        with tempfile.TemporaryDirectory() as tmp:
            wire(tmp, "session_b", "agent-3", turn(1, finish=False), tail=b'{"truncated":')
            record, = index_kimi_sessions(tmp)
            self.assertTrue(record["incomplete"])
            self.assertTrue(record["parent_missing"])
            self.assertEqual(record["malformed_lines"], [4])
            self.assertEqual(record["turns_completed"], 0)

    def test_kimi_index_counts_unmatched_tool_calls(self):
        with tempfile.TemporaryDirectory() as tmp:
            wire(tmp, "session_c", "main", [
                {"type": "turn.prompt", "input": []},
                {"type": "context.append_loop_event",
                 "event": {"type": "tool.call", "toolCallId": "pending"}},
                {"type": "prompt.completed", "promptId": "msg_1", "reason": "completed"}])
            record, = index_kimi_sessions(tmp)
            self.assertTrue(record["incomplete"])
            self.assertEqual(record["unmatched_calls"], ["pending"])

    def test_last_assistant_text_skips_meta_tools_and_damage(self):
        with tempfile.TemporaryDirectory() as tmp:
            console = Path(tmp) / "console.jsonl"
            console.write_text("\n".join([
                '{"role":"meta","type":"system.version","version":"2.1.1"}',
                '{"role":"assistant","tool_calls":[{"id":"t1"}]}',
                '{"role":"tool","tool_call_id":"t1","content":"done"}',
                '{"role":"assistant","content":"第一段"}',
                '{"broken',
                '{"role":"assistant","content":"最终总结"}']) + "\n")
            self.assertEqual(last_assistant_text(console), "最终总结")
            self.assertIsNone(last_assistant_text(Path(tmp) / "missing.jsonl"))

    def test_kimi_finish_writes_summary_unless_agent_wrote_one(self):
        finish = get_backend("kimi")["finish"]
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "logs").mkdir()
            (work / "logs/console.jsonl").write_text('{"role":"assistant","content":"最终总结"}\n')
            (work / "summary.md").write_text("自己写的\n")
            finish(work)
            self.assertEqual((work / "summary.md").read_text(), "自己写的\n")
            (work / "summary.md").unlink()
            finish(work)
            self.assertEqual((work / "summary.md").read_text(), "最终总结\n")
