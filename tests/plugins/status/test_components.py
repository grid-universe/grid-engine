from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.status.components import (
    Status,
    TimeLimit,
    UsageLimit,
)


def test_status_components_store_effects_and_limits() -> None:
    assert Status({1, 2}).effect_ids == {1, 2}
    assert TimeLimit(amount=3).amount == 3
    assert UsageLimit(amount=4).amount == 4


def test_status_components_are_frozen() -> None:
    time_limit = TimeLimit(amount=3)

    with pytest.raises(FrozenInstanceError):
        time_limit.amount = 2
