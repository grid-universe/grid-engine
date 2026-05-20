from grid_universe.plugins.doorkey.intents import UnlockIntent


def test_unlock_intent_targets_agent_locked_entity_and_key() -> None:
    intent = UnlockIntent(agent_id=1, locked_id=2, key_id=3)

    assert intent.agent_id == 1
    assert intent.locked_id == 2
    assert intent.key_id == 3
