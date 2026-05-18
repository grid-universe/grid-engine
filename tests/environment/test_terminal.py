import pytest

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_exit,
    create_hazard,
)
from grid_universe.gridstate.gridstate import GridState
from grid_universe.plugins.position.components import Position

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_health,
    env_agent_position,
    env_from_gridstate,
    observed_world,
)


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_loss_playthrough_stays_terminal_after_later_actions(
    observation_type: str,
) -> None:
    gridstate = GridState(
        3,
        1,
        movement="cardinal",
        objectives=("exit",),
        turn_limit=10,
        step_cost=0,
    )
    gridstate.add((0, 0), create_agent(health=1))
    gridstate.add((1, 0), create_hazard("lava", damage=0, lethal=True))
    gridstate.add((2, 0), create_exit())
    env = env_from_gridstate(gridstate, observation_type)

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
