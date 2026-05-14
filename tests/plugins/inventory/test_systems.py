from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.inventory.intents import (
    AddInventoryItemIntent,
    RemoveInventoryItemIntent,
)
from grid_universe.plugins.inventory.systems import (
    add_inventory_items_system,
    remove_inventory_items_system,
)
from tests.plugins.helpers import add_entity, make_world


def test_add_inventory_items_system_adds_items_to_inventory() -> None:
    world = make_world()
    entity_id = add_entity(world, None, Inventory({1}))
    world.intents.emit(AddInventoryItemIntent(entity_id, 2))

    add_inventory_items_system(world)

    assert world.get(entity_id, Inventory) == Inventory({1, 2})
    assert world.intents.get(AddInventoryItemIntent) == []


def test_remove_inventory_items_system_removes_items_from_inventory() -> None:
    world = make_world()
    entity_id = add_entity(world, None, Inventory({1, 2}))
    world.intents.emit(RemoveInventoryItemIntent(entity_id, 1))

    remove_inventory_items_system(world)

    assert world.get(entity_id, Inventory) == Inventory({2})
    assert world.intents.get(RemoveInventoryItemIntent) == []
