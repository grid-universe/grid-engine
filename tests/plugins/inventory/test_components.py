from grid_universe.plugins.inventory.components import Inventory, InventoryItem


def test_inventory_stores_item_ids() -> None:
    inventory = Inventory({1, 2})

    assert inventory.item_ids == {1, 2}


def test_inventory_item_is_marker_component() -> None:
    assert InventoryItem() == InventoryItem()


def test_inventory_component_is_mutable_state() -> None:
    inventory = Inventory()

    inventory.item_ids.add(1)

    assert inventory.item_ids == {1}
