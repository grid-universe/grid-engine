from grid_universe.plugins.inventory.components import Inventory, InventoryItem
from grid_universe.plugins.inventory.intents import (
    AddInventoryItemIntent,
    RemoveInventoryItemIntent,
)
from grid_universe.plugins.inventory.systems import (
    add_inventory_items_system,
    collect_inventory_items_system,
    remove_inventory_items_system,
)
from grid_universe.plugins.pickup.messages import ItemCollected
from tests.plugins.helpers import add_entity, make_world


def test_collect_inventory_items_system_emits_add_item_intent() -> None:
    world = make_world()
    collector_id = add_entity(world, None, Inventory(set()))
    item_id = add_entity(world, None, InventoryItem())
    world.messages.emit(ItemCollected(collector_id, item_id))

    collect_inventory_items_system(world)

    assert world.intents.get(AddInventoryItemIntent) == [
        AddInventoryItemIntent(collector_id, item_id)
    ]


def test_collect_inventory_items_system_requires_inventory() -> None:
    world = make_world()
    collector_id = add_entity(world)
    item_id = add_entity(world)
    world.messages.emit(ItemCollected(collector_id, item_id))

    collect_inventory_items_system(world)

    assert world.intents.get(AddInventoryItemIntent) == []


def test_collect_inventory_items_system_ignores_unmarked_collected_entities() -> None:
    world = make_world()
    collector_id = add_entity(world, None, Inventory(set()))
    item_id = add_entity(world)
    world.messages.emit(ItemCollected(collector_id, item_id))

    collect_inventory_items_system(world)

    assert world.intents.get(AddInventoryItemIntent) == []


def test_add_inventory_items_system_adds_items_to_inventory() -> None:
    world = make_world()
    entity_id = add_entity(world, None, Inventory({1}))
    world.intents.emit(AddInventoryItemIntent(entity_id, 2))

    add_inventory_items_system(world)

    assert world.get(entity_id, Inventory) == Inventory({1, 2})
    assert world.intents.get(AddInventoryItemIntent) == []


def test_add_inventory_items_system_ignores_entities_without_inventory() -> None:
    world = make_world()
    world.intents.emit(AddInventoryItemIntent(99, 2))

    add_inventory_items_system(world)

    assert world.intents.get(AddInventoryItemIntent) == []


def test_remove_inventory_items_system_removes_items_from_inventory() -> None:
    world = make_world()
    entity_id = add_entity(world, None, Inventory({1, 2}))
    world.intents.emit(RemoveInventoryItemIntent(entity_id, 1))

    remove_inventory_items_system(world)

    assert world.get(entity_id, Inventory) == Inventory({2})
    assert world.intents.get(RemoveInventoryItemIntent) == []


def test_remove_inventory_items_system_ignores_entities_without_inventory() -> None:
    world = make_world()
    world.intents.emit(RemoveInventoryItemIntent(99, 1))

    remove_inventory_items_system(world)

    assert world.intents.get(RemoveInventoryItemIntent) == []
