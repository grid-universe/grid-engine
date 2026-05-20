import warnings
from typing import cast

from grid_engine.core.world import World
from grid_engine.env import (
    EnvObservationName,
    GridEngineEnv,
    ImageObservation,
    StateInfo,
)
from grid_engine.builder import MovementName, ObjectiveNames, WorldBuilder
from grid_engine.plugins.observation_info import InfoEntity, InfoWorld
from grid_engine.plugins.damage.components import Health
from grid_engine.plugins.observation_grid.resources import GridObservation
from grid_engine.plugins.position.components import Position


def env_from_builder(
    builder: WorldBuilder,
    observation_type: str,
    *,
    movement: MovementName = "cardinal",
    objectives: ObjectiveNames = ("exit",),
) -> GridEngineEnv:
    return GridEngineEnv(
        initial_state_fn=lambda seed=0: builder.build(),
        observation_type=cast(EnvObservationName, observation_type),
        movement=movement,
        objectives=objectives,
        render_resolution=48,
    )


def env_world(env: GridEngineEnv) -> World:
    assert env.state is not None
    return env.state


def env_agent_position(env: GridEngineEnv) -> Position:
    assert env.agent_id is not None
    position = env_world(env).get(env.agent_id, Position)
    assert position is not None
    return position


def env_agent_health(env: GridEngineEnv) -> Health:
    assert env.agent_id is not None
    health = env_world(env).get(env.agent_id, Health)
    assert health is not None
    return health


def observed_world(env: GridEngineEnv, obs: object) -> InfoWorld:
    if isinstance(obs, GridObservation):
        return obs.world
    return assert_image_observation(env, obs)["info"]["world"]


def observed_agent(env: GridEngineEnv, obs: object) -> InfoEntity:
    if isinstance(obs, GridObservation):
        assert env.agent_id is not None
        return _grid_entity(obs, env.agent_id)
    return assert_image_observation(env, obs)["info"]["agent"]


def info_world(info: StateInfo) -> InfoWorld:
    return info["world"]


def assert_image_observation(
    env: GridEngineEnv,
    obs: object,
) -> ImageObservation:
    assert isinstance(obs, dict)
    with warnings.catch_warnings(record=True) as records:
        warnings.simplefilter("always")
        assert env.observation_space.contains(obs)
    assert records == []
    return obs


def assert_env_observation(
    env: GridEngineEnv,
    obs: object,
    observation_type: str,
) -> None:
    if observation_type == "grid":
        assert isinstance(obs, GridObservation)
    else:
        assert_image_observation(env, obs)


def _grid_entity(observation: GridObservation, entity_id: int) -> InfoEntity:
    for column in observation.grid:
        for cell in column:
            for entity in cell:
                if entity.get("id") == entity_id:
                    return dict(entity)
    raise AssertionError(f"Grid observation does not contain agent entity {entity_id}")
