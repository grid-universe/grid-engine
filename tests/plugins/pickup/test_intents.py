from grid_universe.plugins.pickup.intents import CollectItemIntent


def test_collect_item_intent_targets_collector_and_item() -> None:
    intent = CollectItemIntent(collector_id=1, item_id=2)

    assert intent.collector_id == 1
    assert intent.item_id == 2
