"""Pluggable tool surface for the agent-native lab."""

from .base import Tool, ToolContext, ToolRequest, ToolResult
from .boltzgen import BoltzgenTool, boltzgen_registry
from .command import CommandTool
from .registry import ToolRegistry
from .science import ScienceTool, science_registry
from .service import ToolService


def lab_registry() -> ToolRegistry:
    """The complete tool surface exposed by the lab CLI."""
    registry = science_registry()
    registry.register(BoltzgenTool())
    return registry


__all__ = ["CommandTool", "Tool", "ToolContext", "ToolRegistry", "ToolRequest",
           "ToolResult", "ToolService", "ScienceTool", "BoltzgenTool",
           "lab_registry", "science_registry", "boltzgen_registry"]
