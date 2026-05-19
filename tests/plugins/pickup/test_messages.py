from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.pickup.messages import ItemCollected


def test_item_collected_message_is_frozen_value_object() -> None:
    message = ItemCollected(collector_id=1, item_id=2)

    assert message == ItemCollected(collector_id=1, item_id=2)
    with pytest.raises(FrozenInstanceError):
        message.item_id = 3
