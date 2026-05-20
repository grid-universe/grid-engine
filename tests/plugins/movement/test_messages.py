from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.position.components import Position


def test_movement_messages_are_frozen_value_objects() -> None:
    resolved = MoveSucceeded(1, Position(0, 0), Position(1, 0))
    blocked = MoveBlocked(1, Position(0, 0), Position(-1, 0))

    assert resolved.to_position == Position(1, 0)
    assert blocked.from_position == Position(0, 0)
    with pytest.raises(FrozenInstanceError):
        resolved.to_position = Position(2, 0)
