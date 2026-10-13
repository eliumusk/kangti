"""The launcher talks to exactly one agent runtime."""
from pathlib import Path
import unittest

from agent import MAIN_PROMPT, NAME, WORKER_PROMPT, argv, check_backend
from settings import ROOT


class AgentTests(unittest.TestCase):
    def test_codex_argv_is_unchanged(self):
        work = ROOT / "runs/x"
        context = {"runtime": {"codex": "assets/codex/bin/codex-0.158.0", "model": "gpt-6-astra",
                               "codex_version": "0.158.0", "web_search": "live"}}
        self.assertEqual(argv(context, work, 3), [
            str(ROOT / "assets/codex/bin/codex-0.158.0"), "-a", "never",
            "-c", "agents.max_concurrent_threads_per_session=3",
            "-c", 'web_search="live"',
            "exec", "--sandbox", "danger-full-access",
            "--json", "--skip-git-repo-check", "--color", "never", "--cd", str(work),
            "--enable", "multi_agent", "--model", "gpt-6-astra",
            "--output-last-message", str(work / "summary.md"), "-"])

    def test_retired_backends_are_rejected(self):
        check_backend(NAME)
        check_backend(None)
        for retired in ("kimi", "claude"):
            with self.assertRaises(ValueError):
                check_backend(retired)

    def test_prompt_paths_exist(self):
        self.assertTrue((ROOT / MAIN_PROMPT).is_file())
        self.assertTrue((ROOT / WORKER_PROMPT).is_file())


if __name__ == "__main__":
    unittest.main()
