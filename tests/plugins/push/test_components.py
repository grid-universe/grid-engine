from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.push.components import Pushable


def test_pushable_is_frozen_marker_component() -> None:
    pushable = Pushable()

    with pytest.raises(FrozenInstanceError):
        pushable.value = True
