"""Flat tool surface for the agent-native lab.

Each tool is one atomic capability with its own name; the CLI exposes them
directly as `lab <name>` commands. There is no bundled pseudo-tool and no
agent-facing meta-command.
"""

from .base import Tool, ToolContext, ToolRequest, ToolResult
from .bindcraft2 import Bindcraft2Tool, bindcraft2_registry
from .boltzgen import BoltzgenTool, boltzgen_registry
from .chai import ChaiTool, chai_registry
from .command import CommandTool
from .esmfold2 import EsmFold2Tool, esmfold2_registry
from .germinal import GerminalTool, germinal_registry
from .iggm import IggmTool, iggm_registry
from .mol1 import Mol1Tool, mol1_registry
from .registry import ToolRegistry
from .rfantibody import RfantibodyTool, rfantibody_registry
from .science import ScienceAtom, science_registry
from .service import ToolService


def lab_registry() -> ToolRegistry:
    """The complete tool surface used by the lab CLI."""
    registry = science_registry()
    registry.register(BoltzgenTool())
    registry.register(RfantibodyTool())
    registry.register(IggmTool())
    registry.register(GerminalTool())
    registry.register(ChaiTool())
    registry.register(Mol1Tool())
    registry.register(EsmFold2Tool())
    registry.register(Bindcraft2Tool())
    return registry


__all__ = ["CommandTool", "Tool", "ToolContext", "ToolRegistry", "ToolRequest",
           "ToolResult", "ToolService", "ScienceAtom", "BoltzgenTool",
           "RfantibodyTool", "IggmTool", "GerminalTool", "ChaiTool", "Mol1Tool",
           "EsmFold2Tool", "Bindcraft2Tool",
           "lab_registry", "science_registry", "boltzgen_registry",
           "rfantibody_registry", "iggm_registry", "germinal_registry",
           "chai_registry", "mol1_registry", "esmfold2_registry", "bindcraft2_registry"]
