from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.pickup.components import Collectible


def test_collectible_is_frozen_marker_component() -> None:
    collectible = Collectible()

    with pytest.raises(FrozenInstanceError):
        collectible.value = True
