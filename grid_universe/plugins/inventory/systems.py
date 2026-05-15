from grid_universe.core.world import World
from grid_universe.plugins.inventory.components import Inventory, InventoryItem
from grid_universe.plugins.inventory.intents import (
    AddInventoryItemIntent,
    RemoveInventoryItemIntent,
)
from grid_universe.plugins.pickup.events import ItemCollected


def collect_inventory_items_system(world: World) -> None:
    for event in world.events.read(ItemCollected, "grid.inventory.collect_items"):
        if world.get(event.collector_id, Inventory) is None:
            continue
        if not world.has(event.item_id, InventoryItem):
            continue
        world.intents.emit(AddInventoryItemIntent(event.collector_id, event.item_id))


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
