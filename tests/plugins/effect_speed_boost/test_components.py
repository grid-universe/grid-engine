from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.effect_speed_boost.components import (
    GrantsSpeedBoost,
    SpeedBoost,
)


def test_grants_speed_boost_stores_move_budget() -> None:
    assert GrantsSpeedBoost(move_budget=3).move_budget == 3


def test_grants_speed_boost_is_frozen() -> None:
    grant = GrantsSpeedBoost(move_budget=2)

    with pytest.raises(FrozenInstanceError):
        grant.move_budget = 3


def test_speed_boost_stores_move_budget() -> None:
    assert SpeedBoost(move_budget=3).move_budget == 3


def test_speed_boost_is_frozen() -> None:
    speed_boost = SpeedBoost(move_budget=2)

    with pytest.raises(FrozenInstanceError):
        speed_boost.move_budget = 3
