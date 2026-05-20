from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.blocking.components import Blocking


def test_blocking_component_is_frozen_marker() -> None:
    blocking = Blocking()

    with pytest.raises(FrozenInstanceError):
        blocking.value = True
