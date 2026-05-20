import pytest

from grid_universe.env import Action
from grid_universe.builder import WorldBuilder
from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.push.components import Pushable

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_position,
    env_from_builder,
    env_world,
    observed_agent,
    observed_world,
)


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_collect_objective_playthrough_wins_on_required_pickup(
    observation_type: str,
) -> None:
    builder = WorldBuilder(2, 1).with_turn_limit(10)
    builder.add_agent((0, 0))
    builder.add_core((0, 0), required=True, reward=6)
    env = env_from_builder(builder, observation_type, objectives=("collect",))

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
    builder = WorldBuilder(2, 1).with_turn_limit(10)
    builder.add_agent((0, 0))
    builder.add_key((0, 0), "red")
    builder.add_door((1, 0), "red")
    env = env_from_builder(builder, observation_type, objectives=("unlock",))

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
    builder = WorldBuilder(4, 1).with_turn_limit(10)
    builder.add_agent((0, 0))
    builder.add_box((1, 0))
    builder.add_push_goal((2, 0))
    env = env_from_builder(builder, observation_type, objectives=("push",))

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
