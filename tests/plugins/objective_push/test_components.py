from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.objective_push.components import PushGoal


def test_push_goal_is_frozen_marker_component() -> None:
    push_goal = PushGoal()

    with pytest.raises(FrozenInstanceError):
        push_goal.value = True
