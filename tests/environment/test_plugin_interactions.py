import pytest

from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_coin,
    create_core,
    create_door,
    create_exit,
    create_hazard,
    create_immunity_effect,
    create_key,
    create_portal,
    create_speed_boost_effect,
)
from grid_universe.gridstate.gridstate import GridState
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


def _combined_plugin_level(seed: int = 1) -> World:
    gridstate = GridState(
        8,
        3,
        movement="cardinal",
        objectives=("collect", "exit"),
        seed=seed,
        turn_limit=20,
        step_cost=0,
    )
    gridstate.add((0, 1), create_agent(health=5))
    gridstate.add((0, 1), create_coin(reward=5))
    gridstate.add((0, 1), create_core(required=True))
    gridstate.add((0, 1), create_key("red"))
    gridstate.add((0, 1), create_speed_boost_effect(move_budget=2, usage=1))
    gridstate.add((0, 1), create_immunity_effect(usage=1))
    gridstate.add((1, 1), create_door("red"))
    gridstate.add((2, 1), create_hazard("spike", damage=3))
    first_portal = create_portal()
    second_portal = create_portal(pair=first_portal)
    gridstate.add((3, 1), first_portal)
    gridstate.add((5, 1), second_portal)
    gridstate.add((6, 1), create_exit())
    gridstate.add((6, 1), create_box())
    return to_world(gridstate)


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
        initial_state_fn=_combined_plugin_level,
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
