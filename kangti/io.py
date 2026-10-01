import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from datetime import datetime, timezone


def now():
    return datetime.now(timezone.utc).isoformat()


def print_status(*values):
    """Progress output must not abort durable work when its reader disconnects."""
    try:
        print(*values, flush=True)
    except BrokenPipeError:
        # Redirect the descriptor too, so Python's final stdout flush cannot
        # turn an otherwise completed campaign into exit status 120.
        with open(os.devnull, "w") as sink:
            os.dup2(sink.fileno(), sys.stdout.fileno())


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
        name = f.name
    os.replace(name, path)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def safe_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", value):
        raise ValueError(f"Invalid identifier: {value!r}")
    return value


def inside(root, relative):
    root = Path(root).resolve()
    value = Path(relative)
    if value.is_absolute():
        raise ValueError("Artifact paths must be relative")
    resolved = (root / value).resolve()
    if not resolved.is_relative_to(root) or resolved == root:
        raise ValueError("Artifact path leaves its workspace")
    return resolved


def resource_path(root, relative):
    """Resolve installed resources in a release's explicitly linked stores.

    Candidate/workspace paths always use inside(); this helper is exclusively
    for trusted operator configuration and checksum-registered resources.
    """
    root = Path(root).resolve()
    value = Path(relative)
    if value.is_absolute() or ".." in value.parts or not value.parts:
        raise ValueError("Resource paths must be project-relative")
    if value.parts[0] in ("shared", "toolchain"):
        store = (root / value.parts[0]).resolve()
        resolved = (root / value).resolve()
        if resolved != store and resolved.is_relative_to(store):
            return resolved
        raise ValueError("Resource path must select a file or subdirectory in its store")
    return inside(root, relative)


@contextlib.contextmanager
def lock(path, blocking=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        try:
            yield
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
