from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.agent.plugin import AgentPlugin
from grid_engine.plugins.blocking.plugin import BlockingPlugin
from grid_engine.plugins.doorkey.systems import (
    collect_keys_system,
    collect_unlock_intents_system,
    publish_metadata_system,
    unlock_system,
)
from grid_engine.plugins.inventory.plugin import InventoryPlugin
from grid_engine.plugins.lifecycle.plugin import LifecyclePlugin
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.pickup.plugin import PickupPlugin
from grid_engine.plugins.position.plugin import PositionPlugin


class DoorKeyPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        BlockingPlugin,
        InventoryPlugin,
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.doorkey.collect_keys",
            collect_keys_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        ),
        SystemSpec(
            "grid.doorkey.collect_unlock_intents",
            collect_unlock_intents_system,
            Schedule.ACTION,
        ),
        SystemSpec(
            "grid.doorkey.unlock",
            unlock_system,
            Schedule.ACTION,
            after={"grid.doorkey.collect_unlock_intents"},
        ),
        SystemSpec(
            "grid.doorkey.publish_metadata",
            publish_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )
