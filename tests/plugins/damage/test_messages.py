from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.damage.messages import EntityDied


def test_entity_died_message_is_frozen_value_object() -> None:
    message = EntityDied(entity_id=1)

    assert message == EntityDied(entity_id=1)
    with pytest.raises(FrozenInstanceError):
        message.entity_id = 2
