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


def resource_path(root, relative):
    return inside(root, relative)


def file_hash(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verified_file(root, entry):
    path = resource_path(root, entry["path"])
    if not path.is_file() or file_hash(path) != entry["sha256"]:
        raise ValueError(f"Registered artifact checksum mismatch: {entry['path']}")
    return path
