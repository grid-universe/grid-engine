import pytest

from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.builder import WorldBuilder
from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.push.components import Pushable

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_health,
    env_agent_position,
    env_world,
    observed_agent,
    observed_world,
)

EXPECTED_INFO_WORLD_KEYS = {
    "height",
    "message",
    "movement",
    "objectives",
    "phase",
    "score",
    "seed",
    "turn",
    "turn_limit",
    "width",
}
EXPECTED_INFO_AGENT_KEYS = {
    "agent",
    "appearance_name",
    "effects",
    "health_current",
    "health_max",
    "id",
    "inventory",
}


def _combined_plugin_world(seed: int = 1) -> World:
    builder = WorldBuilder(8, 3).with_seed(seed).with_turn_limit(20)
    builder.add_agent((0, 1), health=5)
    builder.add_coin((0, 1), reward=5)
    builder.add_core((0, 1), required=True)
    builder.add_key((0, 1), "red")
    builder.add_speed_boost((0, 1), move_budget=2, usage=1)
    builder.add_immunity((0, 1), usage=1)
    builder.add_door((1, 1), "red")
    builder.add_hazard((2, 1), "spike", damage=3)
    first_portal = builder.add_portal((3, 1)).last_entity_id
    builder.add_portal((5, 1), pair=first_portal)
    builder.add_exit((6, 1))
    builder.add_box((6, 1))
    return builder.build()


def _assert_observation_info_contract(
    env: GridUniverseEnv,
    obs: object,
    observation_type: str,
) -> None:
    if observation_type == "image":
        info = env.state_info()
        assert EXPECTED_INFO_WORLD_KEYS <= info["world"].keys()
        assert EXPECTED_INFO_AGENT_KEYS <= info["agent"].keys()
        assert isinstance(obs, dict)
        assert obs["info"] == info
        return

    assert isinstance(obs, GridObservation)
    assert EXPECTED_INFO_WORLD_KEYS <= obs.world.keys()
    agent_position = env_agent_position(env)
    agent_info = observed_agent(env, obs)
    assert EXPECTED_INFO_AGENT_KEYS <= agent_info.keys()
    assert agent_info in obs.grid[agent_position.x][agent_position.y]


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_combined_plugin_playthrough_reaches_win(observation_type: str) -> None:
    env = GridUniverseEnv(
        initial_state_fn=_combined_plugin_world,
        observation_type=observation_type,
        objectives=("collect", "exit"),
        render_resolution=80,
    )

    obs, _ = env.reset()
    assert_env_observation(env, obs, observation_type)
    _assert_observation_info_contract(env, obs, observation_type)
    if isinstance(obs, GridObservation):
        assert obs.world["objectives"] == ("collect", "exit")
        assert any(entity.get("agent") is True for entity in obs.grid[0][1])

    obs, reward, terminated, truncated, _ = env.step(Action.PICK_UP)

    assert_env_observation(env, obs, observation_type)
    _assert_observation_info_contract(env, obs, observation_type)
    assert reward == 5.0
    assert not terminated
    assert not truncated
    agent_info = observed_agent(env, obs)
    assert {item["item_type"] for item in agent_info["inventory"]} == {
        "coin",
        "core",
        "key",
    }
    assert {effect["effect_type"] for effect in agent_info["effects"]} == {
        "IMMUNITY",
        "SPEEDBOOST",
    }

    obs, _, _, _, _ = env.step(Action.USE_KEY)

    agent_info = observed_agent(env, obs)
    assert {item["item_type"] for item in agent_info["inventory"]} == {
        "coin",
        "core",
    }
    assert {effect["effect_type"] for effect in agent_info["effects"]} == {
        "IMMUNITY",
        "SPEEDBOOST",
    }
    assert env_world(env).components(Locked) == {}

    obs, _, _, _, _ = env.step(Action.RIGHT)

    assert env_agent_position(env) == Position(2, 1)
    assert env_agent_health(env).current == 5
    assert observed_agent(env, obs)["effects"] == ()

    env.step(Action.RIGHT)

    assert env_agent_position(env) == Position(5, 1)

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    _assert_observation_info_contract(env, obs, observation_type)
    assert reward == 0.0
    assert terminated
    assert not truncated
    assert env_agent_position(env) == Position(6, 1)
    assert observed_world(env, obs)["phase"] == "win"
    if isinstance(obs, GridObservation):
        assert obs.world["phase"] == "win"
        assert any(entity.get("agent") is True for entity in obs.grid[6][1])
    pushable_id = next(iter(env_world(env).components(Pushable)))
    assert env_world(env).get(pushable_id, Position) == Position(7, 1)
