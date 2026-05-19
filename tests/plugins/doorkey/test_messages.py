from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.doorkey.messages import EntityUnlocked


def test_entity_unlocked_message_is_frozen_value_object() -> None:
    message = EntityUnlocked(entity_id=1, key_id=2)

    assert message == EntityUnlocked(entity_id=1, key_id=2)
    with pytest.raises(FrozenInstanceError):
        message.key_id = 3
