import pytest

from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.factories import (
    create_agent,
    create_door,
    create_exit,
    create_phasing_effect,
)
from grid_universe.gridstate.gridstate import GridState
from grid_universe.plugins.position.components import Position

from tests.environment.helpers import (
    assert_env_observation,
    assert_image_observation,
    env_agent_position,
    info_world,
    observed_agent,
    observed_world,
)


def _phasing_image_level(seed: int = 2) -> World:
    gridstate = GridState(
        3,
        1,
        movement="cardinal",
        objectives=("exit",),
        seed=seed,
        turn_limit=10,
        step_cost=0,
    )
    gridstate.add((0, 0), create_agent())
    gridstate.add((0, 0), create_phasing_effect(usage=1))
    gridstate.add((1, 0), create_door("missing"))
    gridstate.add((2, 0), create_exit())
    return to_world(gridstate)


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_phasing_playthrough_observes_effect_and_win(
    observation_type: str,
) -> None:
    env = GridUniverseEnv(
        initial_state_fn=_phasing_image_level,
        observation_type=observation_type,
        render_resolution=60,
    )

    obs, _ = env.reset()

    assert_env_observation(env, obs, observation_type)
    if observation_type == "image":
        image_obs = assert_image_observation(env, obs)
        assert image_obs["image"].shape == (20, 60, 4)
        assert info_world(image_obs["info"])["movement"] == "cardinal"

    obs, _, terminated, truncated, _ = env.step(Action.PICK_UP)

    assert_env_observation(env, obs, observation_type)
    assert not terminated
    assert not truncated
    assert [
        effect["effect_type"] for effect in observed_agent(env, obs)["effects"]
    ] == ["PHASING"]

    obs, _, _, _, _ = env.step(Action.RIGHT)

    assert env_agent_position(env) == Position(1, 0)
    assert observed_agent(env, obs)["effects"] == ()

    obs, _, terminated, truncated, _ = env.step(Action.RIGHT)

    assert_env_observation(env, obs, observation_type)
    assert terminated
    assert not truncated
    assert observed_world(env, obs)["phase"] == "win"
    assert env_agent_position(env) == Position(2, 0)
