import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from datetime import datetime, timezone


def now():
    return datetime.now(timezone.utc).isoformat()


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


def repo_path(root, relative):
    """Resolve a repository-pinned resource path (config or manifest entry).

    `inside` guards untrusted artifact paths against escaping the workspace and
    therefore resolves symlinks; a dev worktree shares `assets/` through a
    symlink, so repository assets would "escape" it although they are pinned
    by config.toml or a manifest, not chosen by the agent. This resolver joins
    without resolving, which also preserves venv interpreter invocation paths.
    """
    value = Path(relative)
    if value.is_absolute():
        raise ValueError("Repository asset paths must be relative")
    return Path(root) / value


def sequence_changes(original, sequence):
    """1-based (position, before, after) differences between two equal-length sequences."""
    return [(i, a, b) for i, (a, b) in enumerate(zip(original, sequence), 1) if a != b]


def iter_jsonl(path):
    """Yield (line_number, event) per line; event is None for malformed JSON."""
    with Path(path).open("rb") as stream:
        for number, line in enumerate(stream, 1):
            try:
                yield number, json.loads(line)
            except ValueError:
                yield number, None


def file_hash(path):
    with Path(path).open("rb") as stream:
        if hasattr(hashlib, "file_digest"):
            return hashlib.file_digest(stream, "sha256").hexdigest()
        # python < 3.11（远程 GPU 节点只有 3.10）
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
        return h.hexdigest()


def verified_file(root, entry):
    path = repo_path(root, entry["path"])
    if not path.is_file() or file_hash(path) != entry["sha256"]:
        raise ValueError(f"Registered artifact checksum mismatch: {entry['path']}")
    return path
