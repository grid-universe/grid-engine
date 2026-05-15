from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.inventory.systems import (
    add_inventory_items_system,
    collect_inventory_items_system,
    remove_inventory_items_system,
)


@dataclass(frozen=True)
class InventoryPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (PickupPlugin,)

    def build(self, app: App) -> None:
        app.add_system(
            "grid.inventory.collect_items",
            collect_inventory_items_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        )
        app.add_system(
            "grid.inventory.add_items",
            add_inventory_items_system,
            Schedule.CLEANUP,
        )
        app.add_system(
            "grid.inventory.remove_items",
            remove_inventory_items_system,
            Schedule.CLEANUP,
        )
