from grid_universe.actions import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.grid.convert import to_world
from grid_universe.grid.factories import (
    create_agent,
    create_door,
    create_exit,
    create_phasing_effect,
)
from grid_universe.grid.gridstate import GridState
from grid_universe.plugins.position.components import Position

from tests.environment.helpers import assert_image_observation, env_agent_position


def _phasing_image_level(seed: int = 2) -> World:
    gridstate = GridState(
        3,
        1,
        movement="cardinal",
        objective="exit",
        seed=seed,
        turn_limit=10,
        step_cost=0,
    )
    gridstate.add((0, 0), create_agent())
    gridstate.add((0, 0), create_phasing_effect(usage=1))
    gridstate.add((1, 0), create_door("missing"))
    gridstate.add((2, 0), create_exit())
    return to_world(gridstate)


def test_image_env_phasing_playthrough_observes_effect_and_win() -> None:
    env = GridUniverseEnv(
        initial_state_fn=_phasing_image_level,
        observation_type="image",
        render_resolution=60,
    )

    obs, _ = env.reset()

    image_obs = assert_image_observation(env, obs)
    assert image_obs["image"].shape == (20, 60, 4)
    assert image_obs["info"]["config"]["movement"] == "cardinal"

    obs, _, terminated, truncated, _ = env.step(Action.PICK_UP)

    image_obs = assert_image_observation(env, obs)
    assert not terminated
    assert not truncated
    assert [effect["type"] for effect in image_obs["info"]["agent"]["effects"]] == [
        "PHASING"
    ]

    env.step(Action.RIGHT)

    assert env_agent_position(env) == Position(1, 0)
    assert env.state_info()["agent"]["effects"] == ()

    obs, _, terminated, truncated, _ = env.step(Action.RIGHT)

    image_obs = assert_image_observation(env, obs)
    assert terminated
    assert not truncated
    assert image_obs["info"]["status"]["phase"] == "win"
    assert env_agent_position(env) == Position(2, 0)
