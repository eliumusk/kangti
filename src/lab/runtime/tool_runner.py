"""One boundary for invoking a registered scientific adapter."""
from __future__ import annotations

import importlib
import inspect

from kernel.config import ROOT
from kernel.utils import file_hash, read_json
from .results import ToolFailure
from ..tools.base import ToolContext, ToolRequest
from ..tools.science import science_registry


class ToolRunner:
    def __init__(self, lab, progress):
        self.lab = lab
        self.progress = progress

    def run(self, name, params):
        self.progress(f"executing:{name}")
        if name in {"sample", "design", "perturb", "predict", "reward", "doctor", "number"}:
            adapter = science_registry().get(name)
            action = name
        else:
            module = importlib.import_module("lab.tools." + name)
            adapter = getattr(module, name + "_registry")().get(name)
            action = "design" if name == "bindcraft2" else "generate" if name in {
                "boltzgen", "rfantibody", "iggm", "germinal"} else "predict"
        result = adapter.run(ToolRequest(action, params), ToolContext(self.lab.workspace, self.lab.campaign))
        if result.status != "completed":
            if result.outputs.get("error_type") == "ValueError":
                raise ValueError(result.outputs.get("error", f"Invalid {name} input"))
            raise ToolFailure(result.outputs.get("error", f"{name} failed"), stage=name,
                              kind=result.error_kind, retryable=result.retryable,
                              details={"outputs": dict(result.outputs), "artifacts": list(result.artifacts)})
        outputs = dict(result.outputs)
        native = read_json(self.lab.workspace.path(outputs["result_path"])) if outputs.get("result_path") else outputs
        provenance = {"adapter_sha256": file_hash(inspect.getfile(type(adapter))),
                      "contract_sha256": self.lab.campaign.contract_sha256}
        manifest = ROOT / "assets/manifests" / f"{name}.json"
        if manifest.is_file():
            provenance.update(manifest=str(manifest.relative_to(ROOT)), manifest_sha256=file_hash(manifest))
        return native, {"tool": name, "outputs": outputs, "artifacts": list(result.artifacts), **provenance}
