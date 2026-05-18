from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.inventory.systems import (
    add_inventory_items_system,
    collect_inventory_items_system,
    publish_state_system,
    remove_inventory_items_system,
)
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin


@dataclass(frozen=True)
class InventoryPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin, PickupPlugin)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.inventory.collect_items",
            collect_inventory_items_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        ),
        SystemSpec(
            "grid.inventory.add_items", add_inventory_items_system, Schedule.CLEANUP
        ),
        SystemSpec(
            "grid.inventory.remove_items",
            remove_inventory_items_system,
            Schedule.CLEANUP,
        ),
        SystemSpec(
            "grid.inventory.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )
