"""Versioned source releases; shared assets and run evidence stay in place."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

from kangti.io import inside, lock, now, read_json, write_json
from kangti.records.inputs import file_hash


def verify_deployment(root, manifest):
    for relative, sha in manifest["files"].items():
        if file_hash(inside(root, relative)) != sha:
            raise ValueError(f"Deployment changed before launch: {relative}")


def package(root, output):
    root, output = Path(root).resolve(), Path(output).resolve()
    git = lambda *args: subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
    if git("status", "--porcelain"):
        raise ValueError("Commit the reviewed source before packaging a release")
    if output.exists():
        raise ValueError("Release archive already exists")
    files = git("ls-files").splitlines()
    manifest = {"commit": git("rev-parse", "HEAD"), "files": {p: file_hash(root / p) for p in files}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(output, "w:gz") as archive:
        for name in files:
            archive.add(root / name, arcname=name, recursive=False)
        raw = (json.dumps(manifest, indent=2) + "\n").encode()
        info = tarfile.TarInfo("deployment-manifest.json"); info.size = len(raw)
        archive.addfile(info, io.BytesIO(raw))
    return manifest


def install(project, archive_path):
    project = Path(project).resolve()
    releases = project / "releases"; releases.mkdir(exist_ok=True)
    with tarfile.open(archive_path, "r:gz") as archive:
        members = archive.getmembers()
        if any(m.issym() or m.islnk() or not (m.isfile() or m.isdir()) or
               Path(m.name).is_absolute() or ".." in Path(m.name).parts for m in members):
            raise ValueError("Release archive must contain only project-relative regular files")
        manifest = json.load(archive.extractfile("deployment-manifest.json"))
        commit = manifest["commit"]
        if len(commit) != 40 or set(commit) - set("0123456789abcdef"):
            raise ValueError("Release requires a full Git commit")
        destination = releases / commit[:12]
        if destination.exists():
            if read_json(destination / "deployment-manifest.json") != manifest:
                raise ValueError("Existing release manifest differs")
            verify_deployment(destination, manifest)
            return destination
        with tempfile.TemporaryDirectory(prefix=".install-", dir=releases) as tmp:
            stage = Path(tmp)
            archive.extractall(stage)
            verify_deployment(stage, manifest)
            for store in ("runs", "shared", "toolchain"):
                if not (project / store).is_dir():
                    raise ValueError(f"Missing persistent store: {store}")
                (stage / store).symlink_to(project / store, target_is_directory=True)
            stage.rename(destination)
    return destination


def activate(project, release):
    """Switch the default source without replacing code used by pinned runs.

    The first migration archives the old flat source without changing runs or
    shared stores and requires idle runners. Later switches may coexist with
    runs whose execution record names an intact, concrete installed release.
    """
    project, release = Path(project).resolve(), Path(release).resolve()
    if release.parent != project / "releases":
        raise ValueError("Release must be installed in this project's releases directory")
    manifest = read_json(release / "deployment-manifest.json")
    verify_deployment(release, manifest)
    if (project / "current").exists() and not (project / "current").is_symlink():
        raise ValueError("The current release pointer must be a symlink")
    with contextlib.ExitStack() as stack:
        stack.enter_context(lock(project / ".deployment.lock"))
        initial = not (project / "current").is_symlink()
        pinned_runs = []
        for name in (".runner.lock", ".series.lock"):
            for path in (project / "runs").glob("*/" + name):
                try:
                    stack.enter_context(lock(path))
                except BlockingIOError:
                    if initial:
                        raise
                    execution_path = path.parent / "execution.json"
                    if not execution_path.is_file():
                        raise ValueError(f"Active run has no fixed release: {path.parent.name}")
                    execution = read_json(execution_path)
                    source = Path(execution["source_root"])
                    if source != source.resolve() or source.parent != project / "releases":
                        raise ValueError("Active run must use a concrete installed release")
                    source_manifest = read_json(source / "deployment-manifest.json")
                    if execution["commit"] != source_manifest["commit"]:
                        raise ValueError("Active run release differs from its recorded commit")
                    verify_deployment(source, source_manifest)
                    pinned_runs.append(path.parent.name)
        ids = subprocess.check_output(["docker", "ps", "--filter", "name=kangti-", "--format", "{{.ID}}"], text=True).split()
        for container in ids:
            mounts = json.loads(subprocess.check_output(["docker", "inspect", "--format", "{{json .Mounts}}", container], text=True))
            for mount in mounts:
                source = Path(mount["Source"])
                if source.is_relative_to(project):
                    parts = source.relative_to(project).parts
                    if initial or not parts or parts[0] not in ("releases", "runs", "shared", "toolchain"):
                        raise ValueError("An active container depends on mutable project paths")
        entries = ("kangti", "configs", "prompts", "docs", "data", "resources", "research", "scripts",
                   "tests", "bin", "README.md", "pyproject.toml", ".gitignore", ".gitattributes")
        history = None
        if initial:
            history = project / "archive" / ("pre-modular-" + now().replace(":", "").replace("+", "-"))
            history.mkdir(parents=True)
            hashes = {}
            for name in (*entries, "verification"):
                old = project / name
                if not old.exists():
                    continue
                for p in (old.rglob("*") if old.is_dir() else [old]):
                    if p.is_file() and "__pycache__" not in p.parts:
                        hashes[str(p.relative_to(project))] = file_hash(p)
                shutil.move(old, history / name)
            if any(file_hash(history / name) != sha for name, sha in hashes.items()):
                raise ValueError("Legacy source archive hash mismatch")
            write_json(history / "archive-manifest.json", {"archived_at": now(), "files": hashes})
        temporary = project / ".current-next"
        if temporary.is_symlink():
            temporary.unlink()
        temporary.symlink_to(Path("releases") / release.name, target_is_directory=True)
        os.replace(temporary, project / "current")
        for name in entries:
            anchor = project / name
            if not anchor.exists() and not anchor.is_symlink():
                anchor.symlink_to(Path("current") / name, target_is_directory=(release / name).is_dir())
        record = {"activated_at": now(), "release": str(release), "commit": manifest["commit"],
                  "legacy_archive": str(history) if history else None, "pinned_active_runs": pinned_runs}
        write_json(project / "releases" / (release.name + ".activation.json"), record)
        return record
