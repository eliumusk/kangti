"""Generic subprocess-backed tool adapter.

Science-specific adapters can compose this with their own argv builder. The adapter
records raw stdout/stderr under the workspace; it never writes lab state directly.
"""
from __future__ import annotations

from dataclasses import dataclass
import subprocess
import uuid

from utils import now, write_json

from .base import ToolContext, ToolRequest, ToolResult


@dataclass(frozen=True)
class CommandTool:
    name: str
    description: str
    build_argv: object
    timeout: float = 3600.0

    def run(self, request: ToolRequest, context: ToolContext) -> ToolResult:
        argv = [str(item) for item in self.build_argv(request, context)]
        if not argv:
            raise ValueError("CommandTool produced an empty argv")
        run_id = f"tool-{uuid.uuid4().hex[:12]}"
        output = context.workspace.artifacts_dir / "tool-runs" / run_id
        output.mkdir(parents=True)
        record_path = output / "record.json"
        stdout_path = output / "stdout.log"
        stderr_path = output / "stderr.log"
        stdout_relative = stdout_path.relative_to(context.workspace.root).as_posix()
        stderr_relative = stderr_path.relative_to(context.workspace.root).as_posix()
        record = {"name": self.name, "request": {"action": request.action,
                                                 "payload": dict(request.payload)},
                  "argv": argv, "cwd": str(context.workspace.root), "started_at": now()}
        write_json(record_path, record)
        try:
            process = subprocess.run(argv, cwd=context.workspace.root, capture_output=True,
                                     text=True, errors="replace", timeout=self.timeout)
            stdout_path.write_text(process.stdout, encoding="utf-8")
            stderr_path.write_text(process.stderr, encoding="utf-8")
            status = "completed" if process.returncode == 0 else "failed"
            outputs = {"returncode": process.returncode,
                       "stdout_path": stdout_relative, "stderr_path": stderr_relative}
            error = None
        except subprocess.TimeoutExpired as exc:
            stdout_path.write_text(_text(exc.stdout), encoding="utf-8")
            stderr_path.write_text(_text(exc.stderr), encoding="utf-8")
            status = "failed"
            outputs = {"returncode": None, "error": "timeout",
                       "stdout_path": stdout_relative, "stderr_path": stderr_relative}
            error = "timeout"
        except OSError as exc:
            stderr_path.write_text(f"{type(exc).__name__}: {exc}", encoding="utf-8")
            status = "failed"
            outputs = {"returncode": None, "error": f"{type(exc).__name__}: {exc}",
                       "stdout_path": stdout_relative, "stderr_path": stderr_relative}
            error = type(exc).__name__
        record.update(status=status, finished_at=now(),
                      returncode=outputs.get("returncode"), error=error)
        write_json(record_path, record)
        artifacts = tuple(path.relative_to(context.workspace.root).as_posix()
                          for path in (record_path, stdout_path, stderr_path))
        return ToolResult(status=status, outputs=outputs, artifacts=artifacts)


def _text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)
