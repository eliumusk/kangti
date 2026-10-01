"""Freeze target files and verify their content before giving them to a worker."""
import hashlib
import shutil

from kangti.io import inside, read_json, safe_id, write_json


def file_hash(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def snapshot_inputs(root, run_dir, targets):
    manifest = {}
    for target in targets:
        entries = {}
        for field in ("sequence_file", "structure_file"):
            if not target.get(field):
                continue
            source = inside(root, target[field])
            destination = run_dir / "inputs" / safe_id(target["id"]) / (field + source.suffix)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            entries[field] = {"source": target[field], "path": str(destination.relative_to(run_dir)),
                              "sha256": file_hash(destination)}
        manifest[target["id"]] = entries
    write_json(run_dir / "inputs-manifest.json", manifest)


def resolve_target(root, run_dir, target):
    target = dict(target)
    manifest_path = run_dir / "inputs-manifest.json"
    # Legacy runs predate snapshots; keep readable, but record the actual file digest.
    entries = read_json(manifest_path)[target["id"]] if manifest_path.exists() else {}
    for field in ("sequence_file", "structure_file"):
        if not target.get(field):
            continue
        entry = entries.get(field)
        path = inside(run_dir, entry["path"]) if entry else inside(root, target[field])
        actual = file_hash(path)
        if entry and actual != entry["sha256"]:
            raise ValueError("Target input snapshot was modified")
        target[field.replace("_file", "_path")] = str(path)
        target[field.replace("_file", "_sha256")] = actual
    return target
