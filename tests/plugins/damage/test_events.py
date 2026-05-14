from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.damage.events import EntityDied


def test_entity_died_event_is_frozen_value_object() -> None:
    event = EntityDied(entity_id=1)

    assert event == EntityDied(entity_id=1)
    with pytest.raises(FrozenInstanceError):
        event.entity_id = 2
