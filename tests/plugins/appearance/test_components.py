from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.appearance.components import Appearance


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
