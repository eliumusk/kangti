"""What the connection layer hands across its boundary.

`Stage` and `Plan` mirror the task-adapter contract the RSI-Anything runner
executes, so the adapters below can be driven by that runner or by `python -m env`
without being rewritten. `Observation` is the only thing a driver sees after an
episode: counters, never raw artifacts, so no driver has to know how a run
directory is laid out.
"""
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Stage:
    """One command a runner may execute, and what it is expected to leave behind."""
    name: str
    command: tuple
    cwd: Path
    env: dict = field(default_factory=dict)
    expected: tuple = ()
    retry_outputs: tuple = ()

    def as_dict(self):
        return dict(name=self.name, command=list(self.command), cwd=str(self.cwd), env=self.env,
                    expected=[str(path) for path in self.expected],
                    retry_outputs=[str(path) for path in self.retry_outputs])


@dataclass(frozen=True)
class Plan:
    """A recipe resolved into stages, plus files a runner should render first."""
    stages: tuple
    files: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Observation:
    """One episode (one kangti run) as a driver sees it.

    `score` is the discovery quality the reward chain actually certifies: how many
    submitted candidates cleared all fifteen gates. The other counters exist so a
    driver can tell a barren probe from a broken one without reading the run:
    `unfinished` counts reward panels a call was still extending, `truncated` counts
    sessions whose last turn never closed, and `failed_rules` is the whole-batch
    histogram of which gates candidates missed.
    """
    episode: str
    target: str = ""
    site: str = ""
    status: str = "missing"
    submitted: int = 0
    evaluated: int = 0
    passed: int = 0
    unfinished: int = 0
    sessions: int = 0
    truncated: int = 0
    failed_rules: dict = field(default_factory=dict)
    short_circuit: dict = field(default_factory=dict)
    seconds: float = 0.0
    error: str = ""

    @property
    def score(self):
        return self.passed

    def as_dict(self):
        return {"episode": self.episode, "target": self.target, "site": self.site,
                "status": self.status, "score": self.score, "submitted": self.submitted,
                "evaluated": self.evaluated, "passed": self.passed, "unfinished": self.unfinished,
                "sessions": self.sessions, "truncated": self.truncated,
                "failed_rules": self.failed_rules, "short_circuit": self.short_circuit,
                "seconds": self.seconds, "error": self.error}
