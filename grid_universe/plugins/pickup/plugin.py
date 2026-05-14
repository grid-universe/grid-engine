from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.pickup.systems import pickup_system
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class PickupPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (AgentPlugin, PositionPlugin)

    def build(self, app: App) -> None:
        app.add_system(
            "grid.pickup.collect",
            pickup_system,
            Schedule.ACTION,
            before={"grid.position.apply_action"},
        )
