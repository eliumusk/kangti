"""Tool protocol shared by science adapters and tests."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol

from ..domain import Campaign
from ..workspace import Workspace


@dataclass(frozen=True)
class ToolContext:
    workspace: Workspace
    campaign: Campaign
    settings: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolRequest:
    action: str
    payload: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolResult:
    status: str
    outputs: Mapping[str, Any] = field(default_factory=dict)
    artifacts: tuple[str, ...] = ()
    error_kind: str = "tool_error"
    retryable: bool = True


class Tool(Protocol):
    name: str
    description: str

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        ...
