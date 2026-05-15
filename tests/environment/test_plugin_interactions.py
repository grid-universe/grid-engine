from grid_universe.actions import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.grid.convert import to_world
from grid_universe.grid.factories import (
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
from grid_universe.grid.gridstate import GridState
from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.push.components import Pushable

from tests.environment.helpers import env_agent_health, env_agent_position, env_world


def _combined_plugin_level(seed: int = 1) -> World:
    gridstate = GridState(
        8,
        3,
        movement="cardinal",
        objective="collect_exit",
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


def test_gridstate_env_combined_plugin_playthrough_reaches_win() -> None:
    env = GridUniverseEnv(
        initial_state_fn=_combined_plugin_level,
        observation_type="gridstate",
    )

    obs, _ = env.reset()
    assert isinstance(obs, GridState)

    obs, reward, terminated, truncated, _ = env.step(Action.PICK_UP)

    assert isinstance(obs, GridState)
    assert reward == 5.0
    assert not terminated
    assert not truncated
    info = env.state_info()
    assert {item["type"] for item in info["agent"]["inventory"]} == {
        "coin",
        "core",
        "key",
    }
    assert {effect["type"] for effect in info["agent"]["effects"]} == {
        "IMMUNITY",
        "SPEEDBOOST",
    }

    env.step(Action.USE_KEY)

    info = env.state_info()
    assert {item["type"] for item in info["agent"]["inventory"]} == {
        "coin",
        "core",
    }
    assert {effect["type"] for effect in info["agent"]["effects"]} == {
        "IMMUNITY",
        "SPEEDBOOST",
    }
    assert env_world(env).components(Locked) == {}

    env.step(Action.RIGHT)

    assert env_agent_position(env) == Position(2, 1)
    assert env_agent_health(env).current == 5
    assert env.state_info()["agent"]["effects"] == ()

    env.step(Action.RIGHT)

    assert env_agent_position(env) == Position(5, 1)

    obs, reward, terminated, truncated, _ = env.step(Action.RIGHT)

    assert isinstance(obs, GridState)
    assert reward == 0.0
    assert terminated
    assert not truncated
    assert env_agent_position(env) == Position(6, 1)
    assert env.state_info()["status"]["phase"] == "win"
    pushable_id = next(iter(env_world(env).components(Pushable)))
    assert env_world(env).get(pushable_id, Position) == Position(7, 1)
