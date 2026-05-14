from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.pickup.events import ItemCollected


def test_item_collected_event_is_frozen_value_object() -> None:
    event = ItemCollected(collector_id=1, item_id=2)

    assert event == ItemCollected(collector_id=1, item_id=2)
    with pytest.raises(FrozenInstanceError):
        event.item_id = 3
