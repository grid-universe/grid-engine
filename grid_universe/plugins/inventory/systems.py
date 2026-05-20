from grid_universe.core.world import World
from grid_universe.plugins.inventory.components import Inventory, InventoryItem
from grid_universe.plugins.inventory.intents import (
    AddInventoryItemIntent,
    RemoveInventoryItemIntent,
)
from grid_universe.plugins.metadata.components import EntityRefs
from grid_universe.plugins.metadata.ops import (
    publish_entity_state,
)
from grid_universe.plugins.pickup.messages import ItemCollected

COLLECT_INVENTORY_ITEMS_READER = "grid.inventory.collect_items"


def collect_inventory_items_system(world: World) -> None:
    for message in world.messages.read(ItemCollected, COLLECT_INVENTORY_ITEMS_READER):
        if world.get(message.collector_id, Inventory) is None:
            continue
        if not world.has(message.item_id, InventoryItem):
            continue
        world.intents.emit(
            AddInventoryItemIntent(message.collector_id, message.item_id)
        )


def add_inventory_items_system(world: World) -> None:
    for intent in world.intents.drain(AddInventoryItemIntent):
        inventory = world.get(intent.entity_id, Inventory)
        if inventory is None:
            continue
        inventory.item_ids.add(intent.item_id)


def remove_inventory_items_system(world: World) -> None:
    for intent in world.intents.drain(RemoveInventoryItemIntent):
        inventory = world.get(intent.entity_id, Inventory)
        if inventory is None:
            continue
        inventory.item_ids.discard(intent.item_id)


def publish_state_system(world: World) -> None:
    for entity_id, inventory in world.components(Inventory).items():
        publish_entity_state(
            world, entity_id, "inventory", EntityRefs(tuple(sorted(inventory.item_ids)))
        )
