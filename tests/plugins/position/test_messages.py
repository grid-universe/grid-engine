from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.messages import PositionChanged


def test_position_changed_message_is_frozen_value_object() -> None:
    changed = PositionChanged(1, Position(0, 0), Position(1, 0))

    assert changed.to_position == Position(1, 0)
    with pytest.raises(FrozenInstanceError):
        changed.to_position = Position(2, 0)
