"""Tool names, arguments, resource costs and lazy handlers in one place.

Add an adapter and a Tool registration here. Campaign/agent/reward code does
not change when a tool is added. Handlers receive context, arguments, output.
"""
from dataclasses import dataclass
from importlib import import_module
import os


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    arguments: tuple = ()
    expensive: bool = False
    handler: str = ""
    validator: str = ""


TOOLS = {}


def register(tool):
    if tool.name in TOOLS or tool.name in ("list", "budget"):
        raise ValueError(f"Duplicate or reserved tool: {tool.name}")
    TOOLS[tool.name] = tool


SEQUENCE = ("--sequence", {"required": True})
SOURCE = ("--source", {"help": "Workspace-relative A/B PDB; defaults to the target reference"})
SEED = ("--seed", {"type": int, "default": 20260929})
for tool in (
    Tool("inspect", "Check A/B chains, canonical residues and complete backbone (CPU)",
         (("--structure", {"required": True}),)),
    Tool("number", "Derive IMGT domain/CDR positions using the configured numbering tool (CPU)", (SEQUENCE,)),
    Tool("design", "Rosetta mutation/repacking on the supplied or reference backbone (CPU)", (SEQUENCE, SOURCE, SEED)),
    Tool("sample", "ProteinMPNN sequence proposals on a backbone, antigen A fixed (CPU)",
         (SOURCE, ("--positions", {"required": True, "help": "Chain B, 1-based positions/ranges, or all"}),
          ("--count", {"type": int, "default": 16}), ("--temperature", {"type": float, "default": 0.2}), SEED)),
    Tool("predict", "Fresh AF3 using this task's locked measurement protocol (GPU)", (SEQUENCE,), expensive=True),
    Tool("reward", "Fresh metrics and all gates from this task's locked Reward (GPU/CPU)",
         (("--candidates", {"required": True, "help": "JSON array with id, sequence, structure_file"}),),
         expensive=True, validator="kangti.tools.operations:validate_reward_inputs"),
    Tool("doctor", "Verify configured tools, environments and AF3 CUDA readiness"),
):
    register(tool)


def catalog():
    return {name: tool.description for name, tool in TOOLS.items()}


def add_parser(subs):
    parser = subs.add_parser("tools", help="Callable tools using the frozen task context")
    parser.add_argument("--context", default=os.environ.get("KANGTI_TOOL_CONTEXT"))
    commands = parser.add_subparsers(dest="tool", required=True)
    commands.add_parser("list")
    commands.add_parser("budget")
    for tool in TOOLS.values():
        p = commands.add_parser(tool.name, help=tool.description)
        p.add_argument("--output", required=True, help="New workspace-relative output directory")
        for flag, options in tool.arguments:
            p.add_argument(flag, **options)


def execute(context, args, directory):
    spec = TOOLS[args["tool"]]
    module, name = (spec.handler or f"kangti.tools.operations:{spec.name}").split(":")
    return getattr(import_module(module), name)(context, args, directory)


def validate_inputs(context, args):
    validator = TOOLS[args["tool"]].validator
    if validator:
        module, name = validator.split(":")
        getattr(import_module(module), name)(context, args)
