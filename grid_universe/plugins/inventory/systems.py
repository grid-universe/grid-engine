from grid_universe.core.world import World
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.inventory.intents import (
    AddInventoryItemIntent,
    RemoveInventoryItemIntent,
)


def add_inventory_items_system(world: World) -> None:
    for intent in world.intents.drain(AddInventoryItemIntent):
        inventory = world.get(intent.entity_id, Inventory)
        if inventory is None:
            continue
        world.set_component(
            intent.entity_id,
            Inventory,
            Inventory(inventory.item_ids | {intent.item_id}),
        )


def remove_inventory_items_system(world: World) -> None:
    for intent in world.intents.drain(RemoveInventoryItemIntent):
        inventory = world.get(intent.entity_id, Inventory)
        if inventory is None:
            continue
        world.set_component(
            intent.entity_id,
            Inventory,
            Inventory(inventory.item_ids - {intent.item_id}),
        )
