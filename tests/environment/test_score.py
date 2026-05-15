import pytest

from grid_universe.actions import Action
from grid_universe.grid.entity import Entity
from grid_universe.grid.factories import create_agent, create_wall
from grid_universe.grid.gridstate import GridState
from grid_universe.plugins.appearance.components import Appearance
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.score.components import Cost, Reward

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_position,
    env_from_gridstate,
)


@pytest.mark.parametrize("observation_type", ["gridstate", "image"])
def test_env_score_tile_playthrough_applies_current_tile_after_blocked_move(
    observation_type: str,
) -> None:
    gridstate = GridState(
        4,
        1,
        movement="cardinal",
        objective="exit",
        turn_limit=10,
        step_cost=2,
    )
    gridstate.add((0, 0), create_agent())
    gridstate.add(
        (1, 0),
        Entity(
            appearance=Appearance("coin", priority=4),
            reward=Reward(8),
            cost=Cost(3),
        ),
    )
    gridstate.add((2, 0), create_wall())
    env = env_from_gridstate(gridstate, observation_type)

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    assert reward == 3.0
    assert not terminated
    assert not truncated
    assert env_agent_position(env) == Position(1, 0)
    assert env.state_info()["status"] == {"score": 3, "phase": "ongoing", "turn": 1}

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    assert reward == 3.0
    assert not terminated
    assert not truncated
    assert env_agent_position(env) == Position(1, 0)
    assert env.state_info()["status"] == {"score": 6, "phase": "ongoing", "turn": 2}
