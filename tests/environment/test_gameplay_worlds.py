from collections.abc import Callable

import pytest

from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.examples import gameplay_worlds

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_position,
    observed_world,
)


GAMEPLAY_WORLDS = (
    (gameplay_worlds.build_basic_movement, ("exit",)),
    (gameplay_worlds.build_maze_turns, ("exit",)),
    (gameplay_worlds.build_optional_coin, ("exit",)),
    (gameplay_worlds.build_required_one, ("collect", "exit")),
    (gameplay_worlds.build_required_two, ("collect", "exit")),
    (gameplay_worlds.build_key_door, ("exit",)),
    (gameplay_worlds.build_hazard_detour, ("exit",)),
    (gameplay_worlds.build_portal_shortcut, ("exit",)),
    (gameplay_worlds.build_pushable_box, ("exit",)),
    (gameplay_worlds.build_enemy_patrol, ("exit",)),
    (gameplay_worlds.build_power_shield, ("exit",)),
    (gameplay_worlds.build_power_ghost, ("exit",)),
    (gameplay_worlds.build_power_boots, ("exit",)),
    (gameplay_worlds.build_capstone, ("exit",)),
)

MIXED_PLAYTHROUGH_ACTIONS = (
    Action.RIGHT,
    Action.DOWN,
    Action.LEFT,
    Action.UP,
    Action.PICK_UP,
    Action.USE_KEY,
    Action.WAIT,
)


@pytest.mark.parametrize("observation_type", ["grid", "image"])
@pytest.mark.parametrize(
    ("world_index", "build_world", "objectives"),
    tuple(
        (index, build_world, objectives)
        for index, (build_world, objectives) in enumerate(GAMEPLAY_WORLDS)
    ),
    ids=[
        build_world.__name__.removeprefix("build_")
        for build_world, _objective in GAMEPLAY_WORLDS
    ],
)
def test_env_gameplay_world_suite_accepts_mixed_action_playthroughs(
    observation_type: str,
    world_index: int,
    build_world: Callable[..., World],
    objectives: tuple[str, ...],
) -> None:
    env = GridUniverseEnv(
        initial_state_fn=build_world,
        observation_type=observation_type,
        objectives=objectives,
        render_resolution=72,
    )
    obs, _ = env.reset(seed=1000 + world_index)
    assert_env_observation(env, obs, observation_type)

    for turn in range(8):
        action = MIXED_PLAYTHROUGH_ACTIONS[
            (turn + world_index) % len(MIXED_PLAYTHROUGH_ACTIONS)
        ]
        obs, _, terminated, truncated, _ = env.step(action)

        assert_env_observation(env, obs, observation_type)
        assert observed_world(env, obs)["phase"] in {"ongoing", "win", "lose"}
        assert env_agent_position(env) is not None
        if terminated or truncated:
            break
