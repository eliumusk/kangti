"""File-backed cancellation shared across nested process and remote GPU calls."""
import os
from pathlib import Path


class Cancellation:
    def __init__(self, delegate=None):
        self.delegate = delegate
        self.path = os.environ.get("KANGTI_JOB_CANCEL_FILE")

    def is_set(self):
        return bool((self.delegate and self.delegate.is_set()) or (self.path and Path(self.path).exists()))

    def set(self):
        if self.delegate:
            self.delegate.set()
        if self.path:
            Path(self.path).touch()
