from grid_universe.plugins.inventory.intents import (
    AddInventoryItemIntent,
    RemoveInventoryItemIntent,
)


def test_add_inventory_item_intent_stores_entity_and_item_ids() -> None:
    assert AddInventoryItemIntent(entity_id=1, item_id=2) == (
        AddInventoryItemIntent(entity_id=1, item_id=2)
    )


def test_remove_inventory_item_intent_stores_entity_and_item_ids() -> None:
    assert RemoveInventoryItemIntent(entity_id=1, item_id=2) == (
        RemoveInventoryItemIntent(entity_id=1, item_id=2)
    )
