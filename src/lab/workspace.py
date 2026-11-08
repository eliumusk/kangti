"""A schema-2 campaign and immutable content-addressed artifacts."""
from __future__ import annotations

from dataclasses import asdict
import os
from pathlib import Path
import shutil
import tempfile

from kernel.utils import digest, file_hash, inside, read_json, write_json
from .domain import Campaign, SCHEMA_VERSION
from .store import Store


class WorkspaceError(ValueError):
    pass


class Workspace:
    def __init__(self, root):
        self.root = Path(root).resolve()

    @classmethod
    def initialize(cls, root, campaign: Campaign, context: dict):
        workspace = cls(root)
        if (workspace.root / "lab.json").exists():
            raise WorkspaceError("Campaign already exists")
        workspace.root.mkdir(parents=True, exist_ok=True)
        workspace.artifacts_dir.mkdir(exist_ok=True)
        (workspace.root / "scratch").mkdir(exist_ok=True)
        workspace.journal_path.touch(exist_ok=False)
        (workspace.root / ".journal.lock").touch()
        write_json(workspace.root / "inputs/contract.json", {"sha256": digest(context), "context": context})
        write_json(workspace.config_path, {"schema_version": SCHEMA_VERSION,
                                           "campaign": asdict(campaign)})
        return workspace

    @classmethod
    def open(cls, root):
        workspace = cls(root)
        value = read_json(workspace.config_path)
        if value.get("schema_version") != SCHEMA_VERSION:
            raise WorkspaceError("Unsupported campaign schema; create a new campaign and explicitly import inputs")
        campaign = Campaign(**value["campaign"])
        workspace.context(expected=campaign.contract_sha256)
        return workspace

    @property
    def config_path(self):
        return self.root / "lab.json"

    @property
    def artifacts_dir(self):
        return self.root / "artifacts"

    @property
    def journal_path(self):
        return self.root / "journal.jsonl"

    def campaign(self):
        return Campaign(**read_json(self.config_path)["campaign"])

    def context(self, expected=None):
        from .contract import read
        return read(self.root, expected or self.campaign().contract_sha256)

    def path(self, relative):
        return inside(self.root, relative)

    def freeze(self, source, *, suffix=None):
        source = Path(source)
        if not source.is_file() or source.stat().st_size == 0:
            raise ValueError(f"Input is missing or empty: {source}")
        sha = file_hash(source)
        extension = suffix or source.suffix.lower()
        if not extension or not extension.startswith(".") or "/" in extension:
            raise ValueError("Artifact extension is invalid")
        path = self.artifacts_dir / "objects" / f"{sha}{extension}"
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            if file_hash(path) != sha:
                raise WorkspaceError("Stored immutable artifact is corrupt")
        else:
            descriptor, temporary = tempfile.mkstemp(dir=path.parent)
            os.close(descriptor)
            try:
                shutil.copyfile(source, temporary)
                if file_hash(temporary) != sha:
                    raise WorkspaceError("Input changed while being imported")
                os.replace(temporary, path)
            finally:
                Path(temporary).unlink(missing_ok=True)
        return path.relative_to(self.root).as_posix(), sha
