import pytest

from grid_universe.env import Action
from grid_universe.builder import WorldBuilder
from grid_universe.plugins.position.components import Position

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_health,
    env_agent_position,
    env_from_builder,
    observed_world,
)


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_loss_playthrough_stays_terminal_after_later_actions(
    observation_type: str,
) -> None:
    builder = WorldBuilder(3, 1).with_turn_limit(10)
    builder.add_agent((0, 0), health=1)
    builder.add_hazard((1, 0), "lava", damage=0, lethal=True)
    builder.add_exit((2, 0))
    env = env_from_builder(builder, observation_type)

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    assert reward == 0.0
    assert not terminated
    assert truncated
    assert env_agent_position(env) == Position(1, 0)
    assert env_agent_health(env).current == 0
    assert {
        key: observed_world(env, obs)[key] for key in ("score", "phase", "turn")
    } == {
        "score": 0,
        "phase": "lose",
        "turn": 1,
    }

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    assert reward == 0.0
    assert not terminated
    assert truncated
    assert env_agent_position(env) == Position(1, 0)
    assert {
        key: observed_world(env, obs)[key] for key in ("score", "phase", "turn")
    } == {
        "score": 0,
        "phase": "lose",
        "turn": 1,
    }
