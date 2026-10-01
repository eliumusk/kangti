"""Durable wall-clock budget shared by normal execution and crash recovery."""
from datetime import datetime
import time


class RunBudget:
    def __init__(self, state, total_seconds):
        self.total_seconds = total_seconds
        wall = time.time()
        deadline = state.get("deadline_unix")
        if deadline is None:
            consumed = state.get("elapsed_seconds", 0)
            if state.get("status") == "running" and state.get("last_started_at"):
                consumed += max(0, wall - datetime.fromisoformat(state["last_started_at"]).timestamp())
            deadline = wall + max(0, total_seconds - consumed)
        state["deadline_unix"] = deadline
        self.deadline = time.monotonic() + max(0, deadline - wall)

    def remaining(self):
        return max(0, self.deadline - time.monotonic())

    def checkpoint(self, state):
        state["elapsed_seconds"] = round(self.total_seconds - self.remaining(), 3)
