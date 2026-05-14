from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.overlap.systems import detect_overlap_system
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class OverlapPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.overlap.detect",
            detect_overlap_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_resolve"},
            before={"grid.position.apply_reactions", "grid.position.snapshot"},
        )
