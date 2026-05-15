from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.appearance.components import Appearance, DirectionIndicator


def test_appearance_stores_rendering_metadata() -> None:
    appearance = Appearance(
        name="wall",
        priority=9,
        icon=True,
        background=True,
    )

    assert appearance.name == "wall"
    assert appearance.priority == 9
    assert appearance.icon
    assert appearance.background


def test_appearance_is_frozen() -> None:
    appearance = Appearance(name="wall")

    with pytest.raises(FrozenInstanceError):
        appearance.name = "floor"


def test_direction_indicator_stores_transient_movement_metadata() -> None:
    indicator = DirectionIndicator(direction=(1, 0), count=2)

    assert indicator.direction == (1, 0)
    assert indicator.count == 2
