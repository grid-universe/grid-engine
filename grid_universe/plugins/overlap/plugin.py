from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.overlap.systems import detect_overlap_system
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class OverlapPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.overlap.detect",
            detect_overlap_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_resolve"},
            before={"grid.position.apply_reactions", "grid.position.snapshot"},
        ),
    )
