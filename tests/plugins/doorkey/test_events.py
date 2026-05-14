from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.doorkey.events import EntityUnlocked


def test_entity_unlocked_event_is_frozen_value_object() -> None:
    event = EntityUnlocked(entity_id=1, key_id=2)

    assert event == EntityUnlocked(entity_id=1, key_id=2)
    with pytest.raises(FrozenInstanceError):
        event.key_id = 3
