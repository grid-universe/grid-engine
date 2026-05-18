import warnings

import pytest

from grid_universe.core.world import World
from grid_universe.core.resources import ResourceError
from grid_universe.env import Action
from grid_universe.env import GridUniverseEnv
from grid_universe.examples.gameplay_levels import build_level_basic_movement
from grid_universe.examples.maze import generate
from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.factories import create_agent, create_exit
from grid_universe.gridstate.gridstate import GridState
from grid_universe.plugins.observation_grid.resources import GridObservation


def _layout_signature(observation: GridObservation) -> tuple[tuple[int, int, str], ...]:
    return tuple(
        sorted(
            (
                x,
                y,
                str(entity.get("appearance_name", "")),
            )
            for x in range(observation.width)
            for y in range(observation.height)
            for entity in observation.grid[x][y]
        )
    )


def _agent_position(observation: GridObservation) -> tuple[int, int]:
    for x in range(observation.width):
        for y in range(observation.height):
            if any(entity.get("agent") is True for entity in observation.grid[x][y]):
                return x, y
    raise AssertionError("agent not found in grid observation")


def _assert_observation_matches_space(env: GridUniverseEnv, obs: object) -> None:
    with warnings.catch_warnings(record=True) as records:
        warnings.simplefilter("always")
        assert env.observation_space.contains(obs)

    assert records == []


def test_image_env_reset_and_step_observations_match_space() -> None:
    env = GridUniverseEnv(
        initial_state_fn=generate,
        width=9,
        height=9,
        seed=7,
        objectives=("collect", "exit"),
        render_resolution=72,
    )

    obs, _ = env.reset()
    _assert_observation_matches_space(env, obs)

    obs, _, _, _, _ = env.step(Action.RIGHT)
    _assert_observation_matches_space(env, obs)


def test_image_env_space_uses_actual_reset_state_shape() -> None:
    env = GridUniverseEnv(
        initial_state_fn=build_level_basic_movement,
        render_resolution=70,
    )

    obs, _ = env.reset()

    assert isinstance(obs, dict)
    assert obs["image"].shape == (50, 70, 4)
    _assert_observation_matches_space(env, obs)


def test_grid_env_reset_seed_overrides_initial_state_seed() -> None:
    env = GridUniverseEnv(
        initial_state_fn=generate,
        width=9,
        height=9,
        observation_type="grid",
        objectives=("collect", "exit"),
    )

    first, _ = env.reset(seed=1)
    second, _ = env.reset(seed=1)
    third, _ = env.reset(seed=2)

    assert isinstance(first, GridObservation)
    assert isinstance(second, GridObservation)
    assert isinstance(third, GridObservation)
    assert _layout_signature(first) == _layout_signature(second)
    assert _layout_signature(first) != _layout_signature(third)


def test_env_uses_one_app_across_resets() -> None:
    def build_world(seed: int = 0) -> World:
        gridstate = GridState(
            3,
            1,
            movement="cardinal",
            objectives=("exit",),
            seed=seed,
        )
        gridstate.add((0, 0), create_agent())
        gridstate.add((2, 0), create_exit())
        return to_world(gridstate)

    env = GridUniverseEnv(
        initial_state_fn=build_world,
        observation_type="grid",
        seed=0,
    )
    app = env._app

    env.reset(seed=1)

    assert env._app is app


def test_grid_observation_can_snapshot_loaded_world() -> None:
    gridstate = GridState(3, 1, movement="cardinal", objectives=("exit",))
    gridstate.add((0, 0), create_agent())
    gridstate.add((2, 0), create_exit())
    env = GridUniverseEnv(
        initial_state_fn=lambda seed=0: to_world(gridstate),
        observation_type="grid",
    )

    obs, _ = env.reset()

    assert isinstance(obs, GridObservation)
    assert obs.width == 3
    assert obs.height == 1
    assert any(entity.get("agent") is True for entity in obs.grid[0][0])
    assert any(entity.get("appearance_name") == "exit" for entity in obs.grid[2][0])


def test_env_steps_world_in_place() -> None:
    env = GridUniverseEnv(
        initial_state_fn=build_level_basic_movement,
        observation_type="grid",
    )
    world = env.state

    env.step(Action.RIGHT)

    assert env.state is world


def test_grid_step_observations_are_snapshots() -> None:
    gridstate = GridState(3, 1, movement="cardinal", objectives=("exit",))
    gridstate.add((0, 0), create_agent())
    gridstate.add((2, 0), create_exit())
    env = GridUniverseEnv(
        initial_state_fn=lambda seed=0: to_world(gridstate),
        observation_type="grid",
    )
    first, _ = env.reset()
    assert isinstance(first, GridObservation)

    second, _, _, _, _ = env.step(Action.RIGHT)
    assert isinstance(second, GridObservation)

    assert first is not second
    assert _agent_position(first) == (0, 0)
    assert _agent_position(second) == (1, 0)


def test_grid_env_does_not_expose_observation_info() -> None:
    env = GridUniverseEnv(
        initial_state_fn=build_level_basic_movement,
        observation_type="grid",
    )

    with pytest.raises(ResourceError, match="Missing resource: ObservationInfo"):
        env.state_info()


def test_env_initial_state_fn_must_return_world() -> None:
    gridstate = GridState(3, 1, movement="cardinal", objectives=("exit",))

    with pytest.raises(TypeError, match="must return World"):
        GridUniverseEnv(initial_state_fn=lambda seed=0: gridstate)
