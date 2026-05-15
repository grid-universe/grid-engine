from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.doorkey.systems import (
    collect_keys_system,
    collect_unlock_intents_system,
    publish_metadata_system,
    unlock_system,
)
from grid_universe.plugins.inventory.plugin import InventoryPlugin
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class DoorKeyPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        BlockingPlugin,
        InventoryPlugin,
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.doorkey.collect_keys",
            collect_keys_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        )
        app.add_system(
            "grid.doorkey.collect_unlock_intents",
            collect_unlock_intents_system,
            Schedule.ACTION,
        )
        app.add_system(
            "grid.doorkey.unlock",
            unlock_system,
            Schedule.ACTION,
            after={"grid.doorkey.collect_unlock_intents"},
        )
        app.add_system(
            "grid.doorkey.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )
