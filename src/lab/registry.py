"""Single operation catalog: CLI parameters, server validation and method discovery."""
from dataclasses import dataclass, field
import math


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
        return {"name": self.name, "description": self.description, "inputs": self.inputs,
                "outputs": self.outputs, "timeout_seconds": self.timeout,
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
              {"trajectories": P(int, 8, 1, 64), "passing_designs": P(int, 2, 1, 64)},
              "frozen target/site", "candidate set; native acceptance is not a V4 pass"),
    Operation("generate", "bindcraft2", "Gradient VHH design with forced targeting", "bindcraft2",
              {"final_designs": P(int, 2, 1, 20), "max_trajectories": P(int, 40, 1, 200)},
              "frozen target/site hotspots", "candidate set; zero accepted is a valid empty result", 7500),
    Operation("generate", "mpnn", "Sample B-chain sequences on a chosen backbone", "sample",
              {"positions": P(str, "all"), "count": P(int, 8, 1, 64),
               "temperature": P(float, .2, .000001, 1.), "seed": P(int, 20260929, 1)},
              "one structure ID or campaign seed", "sequence-only candidate set; CPU", 1200),
    Operation("structure", "repack", "Apply equal-length sequences to a backbone", "design",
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
    Operation("evaluate", "v4", "Fixed owner-published V4 evaluation", "reward", {},
              "candidate/structure/set IDs with original submitted structures", "evaluation IDs and pass/fail/incomplete", 14400),
    Operation("inspect", "input", "Validate stored sequence/structure; optional ANARCII numbering", None,
              {"number": P(bool, False)}, "candidate/structure/set IDs", "validation and optional numbering", 600),
    Operation("tools", "check", "Check fixed scientific environment", "doctor", {}, "frozen campaign", "environment status", 600),
]
OPERATIONS = {op.name: op for op in OPS}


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
    return {**request, "parameters": op.normalize(params), "refs": refs}
