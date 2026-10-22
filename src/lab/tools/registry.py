"""Name-based tool registry.

The agent sees names and descriptions; the harness never chooses a tool for it.
"""
from __future__ import annotations


class ToolRegistry:
    def __init__(self):
        self._tools = {}

    def register(self, tool, *, replace: bool = False) -> None:
        name = getattr(tool, "name", None)
        if not isinstance(name, str) or not name.strip():
            raise ValueError("tool.name must be a non-empty string")
        if name in self._tools and not replace:
            raise ValueError(f"tool already registered: {name}")
        self._tools[name] = tool

    def get(self, name: str):
        try:
            return self._tools[name]
        except KeyError as exc:
            raise KeyError(f"unknown tool: {name}") from exc

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._tools))

    def describe(self) -> list[dict]:
        values = []
        for name in self.names():
            tool = self._tools[name]
            entry = {"name": name, "description": getattr(tool, "description", "")}
            if hasattr(tool, "actions"):
                entry["actions"] = tool.actions
            values.append(entry)
        return values
