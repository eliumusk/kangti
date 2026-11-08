"""Small execution results shared by Lab action handlers."""


class ToolFailure(RuntimeError):
    def __init__(self, message, *, stage, details=None, kind="tool_error", retryable=True):
        super().__init__(message)
        self.stage = stage
        self.details = details or {}
        self.kind = kind
        self.retryable = retryable


def outcome(data, *, production="not_applicable"):
    return {"execution": "succeeded", "production": production, "data": data}
