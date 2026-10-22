"""Agent-native lab harness.

The agent is the search algorithm. This package is the instrumented lab it works in:
append-only evidence, rebuildable memory, pluggable tools and a fixed evaluator.
"""

from .lab import Lab
from .memory import CampaignMemory
from .workspace import Workspace

__all__ = ["CampaignMemory", "Lab", "Workspace"]
