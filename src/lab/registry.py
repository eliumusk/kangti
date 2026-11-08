"""Single operation catalog: CLI parameters, server validation and method discovery."""
from dataclasses import dataclass, field
import math
from .transparency import PREDICTION_MECHANISM, REPACK_MECHANISM


@dataclass(frozen=True)
class Parameter:
    type: type
    default: object = None
    minimum: float | None = None
    maximum: float | None = None
    choices: tuple = ()
    help: str = ""

    def validate(self, value, name):
        if value is None:
            return None
        if self.type is float and type(value) is int:
            value = float(value)
        if type(value) is not self.type:
            raise ValueError(f"{name} must be {self.type.__name__}")
        if isinstance(value, (int, float)) and (not math.isfinite(value) or
                self.minimum is not None and value < self.minimum or
                self.maximum is not None and value > self.maximum):
            raise ValueError(f"{name} must be between {self.minimum} and {self.maximum}")
        if self.choices and value not in self.choices:
            raise ValueError(f"{name} must be one of {self.choices}")
        return value


@dataclass(frozen=True)
class Operation:
    action: str
    method: str
    description: str
    adapter: str | None = None
    parameters: dict[str, Parameter] = field(default_factory=dict)
    inputs: str = ""
    outputs: str = ""
    timeout: int = 7200
    default_visible: bool = True

    @property
    def name(self):
        return f"{self.action}.{self.method}"

    def normalize(self, values):
        unknown = set(values) - set(self.parameters)
        if unknown:
            raise ValueError(f"Unsupported {self.name} parameters: {sorted(unknown)}")
        return {name: spec.validate(values.get(name, spec.default), name)
                for name, spec in self.parameters.items() if values.get(name, spec.default) is not None}

    def describe(self):
        types = {int: "integer", float: "number", str: "string", bool: "boolean"}
        properties = {}
        for name, parameter in self.parameters.items():
            item = {"type": types[parameter.type]}
            if parameter.default is not None:
                item["default"] = parameter.default
            if parameter.minimum is not None:
                item["minimum"] = parameter.minimum
            if parameter.maximum is not None:
                item["maximum"] = parameter.maximum
            if parameter.choices:
                item["enum"] = list(parameter.choices)
            properties[name] = item
        return {"name": self.name, "description": self.description, "inputs": self.inputs,
                "default_visible": self.default_visible,
                "outputs": self.outputs, "timeout_seconds": self.timeout,
                "parameter_schema": {"type": "object", "additionalProperties": False, "properties": properties},
                "parameters": {name: {"type": p.type.__name__, "default": p.default,
                                      "minimum": p.minimum, "maximum": p.maximum,
                                      "choices": list(p.choices), "description": p.help}
                               for name, p in self.parameters.items()}}


P = Parameter
OPS = [
    Operation("generate", "boltzgen", "New VHH backbones and poses", "boltzgen",
              {"num_designs": P(int, 16, 1, 256), "budget": P(int, 8, 1, 256), "scaffold": P(str, "7eow")},
              "frozen target + scaffold", "candidate set with structures and native metrics"),
    Operation("generate", "rfantibody", "RFdiffusion → MPNN → RF2", "rfantibody",
              {"num_designs": P(int, 16, 1, 128), "seqs_per_struct": P(int, 4, 1, 8),
               "loops": P(str, "H1:7,H2:6,H3:5-13")}, "frozen target/site", "candidate set with structures"),
    Operation("generate", "iggm", "CDR sequence/structure co-design", "iggm",
              {"num_samples": P(int, 8, 1, 32), "temperature": P(float, 1., .1, 1.5),
               "region": P(str, "cdr3", choices=("cdr3", "cdr-all"))},
              "frozen seed binder and CDR positions", "candidate set with structures"),
    Operation("generate", "germinal", "Iterative VHH design", "germinal",
              {"trajectories": P(int, 8, 1, 64), "passing_designs": P(int, 2, 1, 16)},
              "frozen target/site", "candidate set; native acceptance is not a V4 pass"),
    Operation("generate", "bindcraft2",
              "High-cost gradient VHH design with forced targeting. Use when this search route "
              "addresses a specific design hypothesis and the remaining budget permits it. "
              "A batch can occupy one GPU for tens of minutes or longer; candidates are returned "
              "when the batch ends. Start with a small trajectory budget, inspect yield and elapsed "
              "time before expanding, and leave time for V4 evaluation. Optional, not a required step.", "bindcraft2",
              {"final_designs": P(int, 2, 1, 20, help="Desired internal accepted count; may not be reached"),
               "max_trajectories": P(int, 40, 1, 200, help="Total search attempts, not candidate count; use a small pilot when cost is unknown")},
              "frozen target/site hotspots", "candidate set; zero accepted is a valid empty result", 7500, False),
    Operation("generate", "mpnn", "Sample B-chain sequences on a chosen backbone", "sample",
              {"positions": P(str, "all"), "count": P(int, 8, 1, 64),
               "temperature": P(float, .2, .000001, 1.), "seed": P(int, 20260929, 1)},
              "one structure ID or campaign seed", "sequence-only candidate set; CPU", 1200),
    Operation("structure", "repack", REPACK_MECHANISM, "design",
              {"seed": P(int, 20260929, 1)}, "candidate/set IDs plus source structure or seed",
              "candidate set with new design structures", 3600),
    Operation("structure", "perturb", "Rigid body twist/tilt; sequence unchanged", "perturb",
              {"count": P(int, 16, 1, 256), "mode": P(str, "twist", choices=("twist", "tilt")),
               "angle_max": P(float, 30., .000001, 180.)}, "one structure ID", "same candidate, multiple pose structures"),
    Operation("structure", "prepare", "Normalize explicit chain selection and numbering", None,
              {"target_chain": P(str, "A"), "binder_chain": P(str, "B"), "model_index": P(int, 0, 0)},
              "PDB/mmCIF file in scratch; explicit chains", "validated design structure; no invented atoms"),
    Operation("predict", "af3", "Fresh AF3 prediction without Reward", "predict", {},
              "candidate/set IDs", "prediction IDs, structures and native confidence", 3700),
    Operation("predict", "chai", "Chai-1 sequence-based structure prediction", "chai",
              {"seed": P(int, 0, 0)}, "candidate/structure/set IDs", "prediction IDs and native confidence", 1800),
    Operation("predict", "mol1", "Mol-1 with registered target MSA and interface metrics", "mol1",
              {"seed": P(int, 0, 0)}, "candidate/structure/set IDs", "prediction IDs, ipSAE/pDockQ2 and source hashes", 1800),
    Operation("measure", "esmfold2", "ESMFold2-base300M distogram-derived contacts/distances", "esmfold2", {},
              "candidate/structure/set IDs", "measurement IDs; no structure, native ipTM/pLDDT/PAE or verdict", 1800),
    Operation("evaluate", "v4", "Fixed owner-published V4 evaluation. " + PREDICTION_MECHANISM, "reward", {},
              "candidate/structure/set IDs with original submitted design structures",
              "evaluation IDs, pass/fail/incomplete, evaluation_reused and prediction_reused_from; "
              "exact evaluation replay performs no calculation; different poses share sequence prediction", 14400),
    Operation("inspect", "input", "Validate stored sequence/structure; optional ANARCII numbering", None,
              {"number": P(bool, False)}, "candidate/structure/set IDs", "validation and optional numbering", 600),
    Operation("tools", "check", "Check V4 evaluator dependencies: AF3 CUDA, numbering, ProteinMPNN and PyRosetta", "doctor", {},
              "frozen campaign", "V4 environment status; generator readiness is verified separately before fleet launch", 600),
]
OPERATIONS = {op.name: op for op in OPS}


def describe(op, lab=None):
    """Metadata and observed costs, with availability explicitly limited to path checks."""
    from pathlib import Path
    from datetime import datetime
    from statistics import median
    from kernel.config import ROOT
    data = op.describe()
    environments = {"mpnn": "numbering", "repack": "biology", "perturb": "biology",
                    "prepare": "biology", "input": "biology", "v4": "af3", "check": "biology"}
    env = environments.get(op.method, op.method)
    paths = [ROOT / "assets/envs" / env / "bin/python"]
    data["availability"] = {"check": "interpreter_path_exists_not_runtime_validation",
                            "available": all(p.is_file() for p in paths),
                            "missing": [str(p) for p in paths if not p.is_file()]}
    data["observed_cost"] = None
    if lab is not None:
        jobs = [j for j in lab.list("job") if j.request["operation"] == op.name]
        finished = [j for j in jobs if j.execution == "succeeded" and j.started_at and j.finished_at]
        times = [(datetime.fromisoformat(j.finished_at) - datetime.fromisoformat(j.started_at)).total_seconds()
                 for j in finished]
        data["observed_cost"] = {"successful_calls": len(times), "median_wall_seconds": round(median(times), 3) if times else None,
                                 "includes_queue_and_recording": True, "latest_execution": jobs[-1].execution if jobs else None}
    return data


def operation(action, method):
    try:
        return OPERATIONS[f"{action}.{method}"]
    except KeyError:
        raise ValueError(f"Unknown operation: {action}.{method}") from None


def normalize(request):
    allowed = {"operation", "parameters", "refs", "experiment", "source", "file", "structure_id"}
    if not isinstance(request, dict) or set(request) - allowed:
        raise ValueError("Unknown job request fields")
    if request.get("operation") not in OPERATIONS:
        raise ValueError("Only registered scientific operations can be submitted")
    op = OPERATIONS[request["operation"]]
    params = request.get("parameters") or {}
    if not isinstance(params, dict):
        raise ValueError("parameters must be an object")
    refs = request.get("refs") or []
    if not isinstance(refs, list) or any(not isinstance(x, str) for x in refs):
        raise ValueError("refs must be a list of object IDs")
    for key in ("experiment", "source", "file", "structure_id"):
        if request.get(key) is not None and not isinstance(request[key], str):
            raise ValueError(f"{key} must be a string")
    if request.get("source") and op.name not in {"generate.mpnn", "structure.repack"}:
        raise ValueError(f"{op.name} does not accept a parent source")
    if request.get("file") and op.name != "structure.prepare":
        raise ValueError(f"{op.name} does not accept a file")
    if op.name == "structure.prepare" and (not request.get("file") or refs):
        raise ValueError("structure.prepare requires --file scratch/<PDB-or-CIF>, not --input IDs; "
                         "registered structure IDs are already prepared and can be used directly")
    if request.get("structure_id") and op.action != "evaluate":
        raise ValueError("Explicit structure selection is only used by evaluate")
    if refs and op.action in {"generate", "tools"}:
        raise ValueError(f"{op.name} does not consume candidate refs; use its documented input")
    return {**request, "parameters": op.normalize(params), "refs": refs}
