from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent


def test_remove_entity_intent_is_frozen_value_object() -> None:
    intent = RemoveEntityIntent(entity_id=1)

    assert intent == RemoveEntityIntent(entity_id=1)
    with pytest.raises(FrozenInstanceError):
        intent.entity_id = 2
