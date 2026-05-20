from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.position.components import Position


def test_position_is_value_object_and_dict_key() -> None:
    assert Position(1, 2) == Position(x=1, y=2)
    assert {Position(1, 2): "agent"}[Position(1, 2)] == "agent"


def test_position_is_frozen() -> None:
    position = Position(1, 2)

    with pytest.raises(FrozenInstanceError):
        position.x = 3
