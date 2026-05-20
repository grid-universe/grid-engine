from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.score.components import Cost, Reward


def test_score_components_store_amounts() -> None:
    assert Reward(amount=5).amount == 5
    assert Cost(amount=2).amount == 2


def test_score_components_are_frozen() -> None:
    reward = Reward(amount=5)

    with pytest.raises(FrozenInstanceError):
        reward.amount = 6
