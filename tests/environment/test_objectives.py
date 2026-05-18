import pytest

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_core,
    create_door,
    create_key,
    create_push_goal,
)
from grid_universe.gridstate.gridstate import GridState
from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.push.components import Pushable

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_position,
    env_from_gridstate,
    env_world,
    observed_agent,
    observed_world,
)


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_collect_objective_playthrough_wins_on_required_pickup(
    observation_type: str,
) -> None:
    gridstate = GridState(
        2,
        1,
        movement="cardinal",
        objectives=("collect",),
        turn_limit=10,
        step_cost=0,
    )
    gridstate.add((0, 0), create_agent())
    gridstate.add((0, 0), create_core(required=True, reward=6))
    env = env_from_gridstate(gridstate, observation_type)

    obs, reward, terminated, truncated, _ = env.step(Action.PICK_UP)

    assert_env_observation(env, obs, observation_type)
    assert reward == 6.0
    assert terminated
    assert not truncated
    assert {
        key: observed_world(env, obs)[key] for key in ("score", "phase", "turn")
    } == {
        "score": 6,
        "phase": "win",
        "turn": 1,
    }
    assert observed_agent(env, obs)["inventory"] == (
        {
            "id": 2,
            "item_type": "core",
            "appearance_name": "core",
            "reward": True,
        },
    )


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_unlock_objective_playthrough_wins_after_key_use(
    observation_type: str,
) -> None:
    gridstate = GridState(
        2,
        1,
        movement="cardinal",
        objectives=("unlock",),
        turn_limit=10,
        step_cost=0,
    )
    gridstate.add((0, 0), create_agent())
    gridstate.add((0, 0), create_key("red"))
    gridstate.add((1, 0), create_door("red"))
    env = env_from_gridstate(gridstate, observation_type)

    obs, reward, terminated, truncated, _ = env.step(Action.PICK_UP)

    assert_env_observation(env, obs, observation_type)
    assert reward == 0.0
    assert not terminated
    assert not truncated
    assert [item["item_type"] for item in observed_agent(env, obs)["inventory"]] == [
        "key"
    ]

    obs, reward, terminated, truncated, _ = env.step(Action.USE_KEY)

    assert_env_observation(env, obs, observation_type)
    assert reward == 0.0
    assert terminated
    assert not truncated
    assert env_world(env).components(Locked) == {}
    assert observed_agent(env, obs)["inventory"] == ()
    assert {
        key: observed_world(env, obs)[key] for key in ("score", "phase", "turn")
    } == {
        "score": 0,
        "phase": "win",
        "turn": 2,
    }


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_push_objective_playthrough_wins_after_box_reaches_goal(
    observation_type: str,
) -> None:
    gridstate = GridState(
        4,
        1,
        movement="cardinal",
        objectives=("push",),
        turn_limit=10,
        step_cost=0,
    )
    gridstate.add((0, 0), create_agent())
    gridstate.add((1, 0), create_box())
    gridstate.add((2, 0), create_push_goal())
    env = env_from_gridstate(gridstate, observation_type)

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    assert reward == 0.0
    assert terminated
    assert not truncated
    assert env_agent_position(env) == Position(1, 0)
    box_id = next(iter(env_world(env).components(Pushable)))
    assert env_world(env).get(box_id, Position) == Position(2, 0)
    assert {
        key: observed_world(env, obs)[key] for key in ("score", "phase", "turn")
    } == {
        "score": 0,
        "phase": "win",
        "turn": 1,
    }
