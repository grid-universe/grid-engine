from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.objective_exit.components import Exit


def test_exit_is_frozen_marker_component() -> None:
    exit_component = Exit()

    with pytest.raises(FrozenInstanceError):
        exit_component.value = True
