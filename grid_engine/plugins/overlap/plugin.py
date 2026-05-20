from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.agent.plugin import AgentPlugin
from grid_engine.plugins.overlap.systems import detect_overlap_system
from grid_engine.plugins.position.plugin import PositionPlugin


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
