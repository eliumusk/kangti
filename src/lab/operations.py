"""Thin dispatcher for registered scientific actions."""
from __future__ import annotations

from .registry import OPERATIONS, normalize
from .runtime.context import ActionContext
from .runtime.results import ToolFailure
from .runtime.tool_runner import ToolRunner


class Operations:
    def __init__(self, lab, progress=None):
        self.lab = lab
        self.progress = progress or (lambda phase, result=None: None)
        self.runner = ToolRunner(lab, self.progress)

    def _call(self, name, params):
        """Adapter seam retained for tests and for one observable tool boundary."""
        return self.runner.run(name, params)

    def _source(self, request):
        return ActionContext(self.lab, self.progress, self._call).source(request)

    def run(self, request, job_id=None):
        request = normalize(request)
        op = OPERATIONS[request["operation"]]
        if op.action not in {"inspect", "tools"}:
            self.lab._experiment(self.lab.store.read(), request.get("experiment"))
        self.progress("validating")
        context = ActionContext(self.lab, self.progress, self._call, job_id)
        if op.action == "generate":
            from .actions.generate import run
            return run(context, op, request)
        if op.action == "structure":
            from .actions.structure import run
            return run(context, op, request)
        if op.action == "predict":
            from .actions.predict import predict
            return predict(context, op, request)
        if op.action == "measure":
            from .actions.measure import run
            return run(context, op, request)
        if op.action == "evaluate":
            from .actions.evaluate import run
            return run(context, op, request)
        if op.action == "inspect":
            from .actions.inspect import run
            return run(context, op, request)
        if op.action == "tools":
            native, source = self._call("doctor", {})
            return {"execution": "succeeded", "production": "not_applicable",
                    "data": {"result": native, "source": source}}
        raise ValueError(f"Unknown operation action: {op.action}")


__all__ = ["Operations", "ToolFailure"]
