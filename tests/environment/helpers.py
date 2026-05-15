import warnings

from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv, ImageObservation, StateInfo
from grid_universe.plugins.observation_info import InfoEntity, InfoWorld
from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.gridstate import GridState
from grid_universe.plugins.damage.components import Health
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.position.components import Position


def env_from_gridstate(
    gridstate: GridState,
    observation_type: str,
) -> GridUniverseEnv:
    return GridUniverseEnv(
        initial_state_fn=lambda seed=0: to_world(gridstate),
        observation_type=observation_type,
        render_resolution=48,
    )


def env_world(env: GridUniverseEnv) -> World:
    assert env.state is not None
    return env.state


def env_agent_position(env: GridUniverseEnv) -> Position:
    assert env.agent_id is not None
    position = env_world(env).get(env.agent_id, Position)
    assert position is not None
    return position


def env_agent_health(env: GridUniverseEnv) -> Health:
    assert env.agent_id is not None
    health = env_world(env).get(env.agent_id, Health)
    assert health is not None
    return health


def env_info_world(env: GridUniverseEnv) -> InfoWorld:
    return env.state_info()["world"]


def env_info_agent(env: GridUniverseEnv) -> InfoEntity:
    return env.state_info()["agent"]


def info_world(info: StateInfo) -> InfoWorld:
    return info["world"]


def assert_image_observation(
    env: GridUniverseEnv,
    obs: object,
) -> ImageObservation:
    assert isinstance(obs, dict)
    with warnings.catch_warnings(record=True) as records:
        warnings.simplefilter("always")
        assert env.observation_space.contains(obs)
    assert records == []
    return obs


def assert_env_observation(
    env: GridUniverseEnv,
    obs: object,
    observation_type: str,
) -> None:
    if observation_type == "grid":
        assert isinstance(obs, GridObservation)
    else:
        assert_image_observation(env, obs)
