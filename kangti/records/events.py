"""Append-only, process-safe events; log only explicitly selected public fields."""
import json

from kangti.io import lock, now


class EventLog:
    def __init__(self, path):
        self.path = path

    def emit(self, event, **fields):
        with lock(self.path.with_suffix(".lock"), blocking=True):
            with self.path.open("a") as stream:
                stream.write(json.dumps({"time": now(), "event": event, **fields},
                                        ensure_ascii=False, allow_nan=False) + "\n")
