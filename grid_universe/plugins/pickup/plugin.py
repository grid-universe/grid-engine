from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.systems import pickup_system, publish_metadata_system
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class PickupPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        MetadataPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.pickup.collect",
            pickup_system,
            Schedule.ACTION,
            before={"grid.position.apply_action"},
        )
        app.add_system(
            "grid.pickup.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )
