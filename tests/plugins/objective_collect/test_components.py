from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.objective_collect.components import Required


def test_required_is_frozen_marker_component() -> None:
    required = Required()

    with pytest.raises(FrozenInstanceError):
        required.value = True
