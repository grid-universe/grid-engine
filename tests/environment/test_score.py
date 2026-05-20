import pytest

from grid_universe.env import Action
from grid_universe.builder import WorldBuilder
from grid_universe.plugins.appearance.components import Appearance
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.score.components import Cost, Reward

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_position,
    env_from_builder,
    observed_world,
)


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_score_tile_playthrough_applies_current_tile_after_blocked_move(
    observation_type: str,
) -> None:
    builder = WorldBuilder(4, 1).with_turn_limit(10).with_step_cost(2)
    builder.add_agent((0, 0))
    builder.add(
        (1, 0),
        Appearance("coin", priority=4),
        Reward(8),
        Cost(3),
    )
    builder.add_wall((2, 0))
    env = env_from_builder(builder, observation_type)

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    assert reward == 3.0
    assert not terminated
    assert not truncated
    assert env_agent_position(env) == Position(1, 0)
    assert {
        key: observed_world(env, obs)[key] for key in ("score", "phase", "turn")
    } == {
        "score": 3,
        "phase": "ongoing",
        "turn": 1,
    }

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    assert reward == 3.0
    assert not terminated
    assert not truncated
    assert env_agent_position(env) == Position(1, 0)
    assert {
        key: observed_world(env, obs)[key] for key in ("score", "phase", "turn")
    } == {
        "score": 6,
        "phase": "ongoing",
        "turn": 2,
    }
