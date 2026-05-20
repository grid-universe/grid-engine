from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.systems import (
    apply_pickup_intents_system,
    collect_pickup_intents_system,
    publish_metadata_system,
)
from grid_universe.plugins.position.plugin import PositionPlugin


class PickupPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        MetadataPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.pickup.collect_intents",
            collect_pickup_intents_system,
            Schedule.ACTION,
            before={"grid.pickup.collect"},
        ),
        SystemSpec(
            "grid.pickup.collect",
            apply_pickup_intents_system,
            Schedule.ACTION,
            after={"grid.pickup.collect_intents"},
            before={"grid.position.apply_action"},
        ),
        SystemSpec(
            "grid.pickup.publish_metadata",
            publish_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )
