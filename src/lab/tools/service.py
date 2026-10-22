"""Execute a registered tool and bind its outcome to the journal."""
from __future__ import annotations

from ..domain import TOOL_FAILED, TOOL_RUNNING
from .base import ToolContext, ToolRequest, ToolResult


class ToolService:
    def __init__(self, lab, registry):
        self.lab = lab
        self.registry = registry

    def run(self, tool_name: str, action: str, payload=None, *,
            experiment_id: str | None = None):
        tool = self.registry.get(tool_name)
        request = ToolRequest(action=action, payload=dict(payload or {}))
        tool_run = self.lab.start_tool_run(
            tool_name, action, request.payload, experiment_id=experiment_id)
        try:
            result = tool.run(request, ToolContext(
                workspace=self.lab.workspace, campaign=self.lab.campaign))
            if not isinstance(result, ToolResult):
                raise TypeError("tool returned a non-ToolResult value")
            if result.status not in ("completed", "failed"):
                raise ValueError(f"invalid tool result status: {result.status}")
            return self.lab.complete_tool_run(
                tool_run.id, status=result.status, outputs=result.outputs,
                artifacts=result.artifacts)
        except Exception as exc:
            current = self.lab.memory.tool_runs[tool_run.id]
            if current.status == TOOL_RUNNING:
                self.lab.complete_tool_run(
                    tool_run.id, status=TOOL_FAILED,
                    error=f"{type(exc).__name__}: {exc}")
            raise
