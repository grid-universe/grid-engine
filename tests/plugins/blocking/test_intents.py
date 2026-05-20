from grid_universe.plugins.blocking.intents import RemoveBlockingIntent


def test_remove_blocking_intent_stores_entity_id() -> None:
    assert RemoveBlockingIntent(entity_id=1) == RemoveBlockingIntent(entity_id=1)
