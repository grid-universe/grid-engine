from collections.abc import Callable

import pytest

from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.examples import gameplay_levels

from tests.environment.helpers import (
    assert_env_observation,
    env_agent_position,
    observed_world,
)


GAMEPLAY_LEVELS = (
    (gameplay_levels.build_level_basic_movement, ("exit",)),
    (gameplay_levels.build_level_maze_turns, ("exit",)),
    (gameplay_levels.build_level_optional_coin, ("exit",)),
    (gameplay_levels.build_level_required_one, ("collect", "exit")),
    (gameplay_levels.build_level_required_two, ("collect", "exit")),
    (gameplay_levels.build_level_key_door, ("exit",)),
    (gameplay_levels.build_level_hazard_detour, ("exit",)),
    (gameplay_levels.build_level_portal_shortcut, ("exit",)),
    (gameplay_levels.build_level_pushable_box, ("exit",)),
    (gameplay_levels.build_level_enemy_patrol, ("exit",)),
    (gameplay_levels.build_level_power_shield, ("exit",)),
    (gameplay_levels.build_level_power_ghost, ("exit",)),
    (gameplay_levels.build_level_power_boots, ("exit",)),
    (gameplay_levels.build_level_capstone, ("exit",)),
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
    ("level_index", "build_level", "objectives"),
    tuple(
        (index, build_level, objectives)
        for index, (build_level, objectives) in enumerate(GAMEPLAY_LEVELS)
    ),
    ids=[
        build_level.__name__.removeprefix("build_level_")
        for build_level, _objective in GAMEPLAY_LEVELS
    ],
)
def test_env_gameplay_level_suite_accepts_mixed_action_playthroughs(
    observation_type: str,
    level_index: int,
    build_level: Callable[..., World],
    objectives: tuple[str, ...],
) -> None:
    env = GridUniverseEnv(
        initial_state_fn=build_level,
        observation_type=observation_type,
        objectives=objectives,
        render_resolution=72,
    )
    obs, _ = env.reset(seed=1000 + level_index)
    assert_env_observation(env, obs, observation_type)

    for turn in range(8):
        action = MIXED_PLAYTHROUGH_ACTIONS[
            (turn + level_index) % len(MIXED_PLAYTHROUGH_ACTIONS)
        ]
        obs, _, terminated, truncated, _ = env.step(action)

        assert_env_observation(env, obs, observation_type)
        assert observed_world(env, obs)["phase"] in {"ongoing", "win", "lose"}
        assert env_agent_position(env) is not None
        if terminated or truncated:
            break
