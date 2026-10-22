"""Campaign workspace layout and path safety."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict
import os
from pathlib import Path
import shutil
import tempfile
from typing import Any, Mapping

from utils import file_hash, inside, read_json, write_json

from .domain import Campaign, SCHEMA_VERSION
from .journal import Journal


class WorkspaceError(RuntimeError):
    """The workspace is missing, dirty or being initialized twice."""


class Workspace:
    CONFIG_NAME = "lab.json"
    JOURNAL_NAME = "journal.jsonl"
    ARTIFACTS_NAME = "artifacts"
    STRUCTURES_NAME = "structures"
    STRUCTURE_SUFFIXES = frozenset({".pdb", ".cif", ".mmcif"})

    def __init__(self, root):
        self.root = Path(root).resolve()

    @classmethod
    def initialize(cls, root, campaign: Campaign, context: Mapping[str, Any] | None = None) -> "Workspace":
        workspace = cls(root)
        if context is not None and not isinstance(context, Mapping):
            raise ValueError("context must be an object")
        if workspace.root.exists() and any(workspace.root.iterdir()):
            raise WorkspaceError(f"workspace is not empty: {workspace.root}")
        workspace.root.mkdir(parents=True, exist_ok=True)
        (workspace.root / cls.ARTIFACTS_NAME).mkdir()
        (workspace.root / cls.JOURNAL_NAME).touch()
        write_json(workspace.root / cls.CONFIG_NAME,
                   {"campaign": asdict(campaign), "context": dict(context or {})})
        return workspace

    @classmethod
    def open(cls, root) -> "Workspace":
        workspace = cls(root)
        if not (workspace.root / cls.CONFIG_NAME).is_file():
            raise WorkspaceError(f"not a lab workspace: {workspace.root}")
        if not (workspace.root / cls.JOURNAL_NAME).is_file():
            raise WorkspaceError(f"workspace has no journal: {workspace.root}")
        if not (workspace.root / cls.ARTIFACTS_NAME).is_dir():
            raise WorkspaceError(f"workspace has no artifacts directory: {workspace.root}")
        workspace.config()
        return workspace

    @property
    def config_path(self) -> Path:
        return self.root / self.CONFIG_NAME

    @property
    def journal_path(self) -> Path:
        return self.root / self.JOURNAL_NAME

    @property
    def artifacts_dir(self) -> Path:
        return self.root / self.ARTIFACTS_NAME

    def config(self) -> dict:
        try:
            value = read_json(self.config_path)
        except (OSError, ValueError) as exc:
            raise WorkspaceError(f"cannot read lab config: {self.config_path}") from exc
        return self._validate_config(value)

    def campaign(self) -> Campaign:
        return Campaign(**self.config()["campaign"])

    def context(self) -> dict:
        return self.config().get("context") or {}

    def journal(self) -> Journal:
        return Journal(self.journal_path)

    def path(self, relative: str) -> Path:
        return inside(self.root, relative)

    def artifact(self, relative: str) -> Path:
        return inside(self.root / self.ARTIFACTS_NAME, relative)

    def freeze_structure(self, source: Path) -> tuple[str, str]:
        """Copy a structure into content-addressed storage.

        The returned digest is computed over the source and verified after the copy, so a
        file that changes during registration can never be journaled under a stale hash.
        """
        sha256 = file_hash(source)
        suffix = source.suffix.lower()
        if suffix not in self.STRUCTURE_SUFFIXES:
            allowed = ", ".join(sorted(self.STRUCTURE_SUFFIXES))
            raise ValueError(f"structure must use one of these suffixes: {allowed}")
        target = self.artifacts_dir / self.STRUCTURES_NAME / f"{sha256}{suffix}"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_file():
            if file_hash(target) != sha256:
                raise WorkspaceError(f"content-addressed structure is corrupt: {target}")
        else:
            descriptor, temporary = tempfile.mkstemp(dir=target.parent, suffix=suffix)
            os.close(descriptor)
            try:
                shutil.copyfile(source, temporary)
                if file_hash(temporary) != sha256:
                    raise WorkspaceError(f"structure changed while being registered: {source}")
                os.replace(temporary, target)
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
        return sha256, target.relative_to(self.root).as_posix()

    @staticmethod
    def _validate_config(value) -> dict:
        if not isinstance(value, dict) or set(value) != {"campaign", "context"}:
            raise WorkspaceError("lab.json must contain exactly campaign and context")
        if not isinstance(value["campaign"], dict) or not isinstance(value["context"], dict):
            raise WorkspaceError("lab.json campaign and context must be objects")
        try:
            campaign = Campaign(**value["campaign"])
        except (TypeError, ValueError) as exc:
            raise WorkspaceError("lab.json has an invalid campaign record") from exc
        if campaign.schema_version != SCHEMA_VERSION:
            raise WorkspaceError("lab.json has an unsupported schema version")
        if not isinstance(campaign.metadata, dict):
            raise WorkspaceError("campaign metadata must be an object")
        if not campaign.id or not campaign.target or not campaign.site or not campaign.created_at:
            raise WorkspaceError("campaign fields must be non-empty")
        return value
