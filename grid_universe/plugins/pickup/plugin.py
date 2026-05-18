from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.systems import pickup_system, publish_metadata_system
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class PickupPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        MetadataPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.pickup.collect",
            pickup_system,
            Schedule.ACTION,
            before={"grid.position.apply_action"},
        ),
        SystemSpec(
            "grid.pickup.publish_metadata",
            publish_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )
