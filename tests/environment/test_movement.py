from collections.abc import Callable
from typing import cast

import pytest

from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.factories import (
    create_agent,
    create_exit,
    create_wall,
)
from grid_universe.gridstate.gridstate import GridState
from grid_universe.plugins.position.components import Position
from grid_universe.presets.default import MovementName

from tests.environment.helpers import assert_env_observation, env_agent_position


def _movement_level(
    movement: str,
    start: tuple[int, int],
    *,
    width: int,
    height: int,
    walls: tuple[tuple[int, int], ...] = (),
) -> Callable[..., World]:
    def build(seed: int = 4) -> World:
        gridstate = GridState(
            width,
            height,
            movement=movement,
            objectives=("exit",),
            seed=seed,
            turn_limit=10,
            step_cost=0,
        )
        gridstate.add(start, create_agent())
        gridstate.add((width - 1, height - 1), create_exit())
        for wall_position in walls:
            gridstate.add(wall_position, create_wall())
        return to_world(gridstate)

    return build


@pytest.mark.parametrize("observation_type", ["grid", "image"])
@pytest.mark.parametrize(
    ("movement", "start", "action", "expected", "width", "height", "walls"),
    [
        ("cardinal", (1, 1), Action.RIGHT, Position(2, 1), 4, 3, ()),
        ("wraparound", (0, 1), Action.LEFT, Position(2, 1), 3, 3, ()),
        ("mirror", (1, 1), Action.LEFT, Position(2, 1), 4, 3, ()),
        ("slippery", (1, 1), Action.RIGHT, Position(3, 1), 5, 3, ((4, 1),)),
        ("gravity", (1, 1), Action.RIGHT, Position(2, 3), 5, 5, ((2, 4),)),
    ],
)
def test_env_movement_variant_playthroughs(
    observation_type: str,
    movement: str,
    start: tuple[int, int],
    action: Action,
    expected: Position,
    width: int,
    height: int,
    walls: tuple[tuple[int, int], ...],
) -> None:
    env = GridUniverseEnv(
        initial_state_fn=_movement_level(
            movement,
            start,
            width=width,
            height=height,
            walls=walls,
        ),
        observation_type=observation_type,
        movement=cast(MovementName, movement),
        render_resolution=50,
    )

    obs, reward, terminated, truncated, _ = env.step(action)

    assert_env_observation(env, obs, observation_type)
    assert reward == 0.0
    assert not terminated
    assert not truncated
    assert env_agent_position(env) == expected


@pytest.mark.parametrize("observation_type", ["grid", "image"])
def test_env_windy_movement_playthrough_uses_deterministic_wind(
    observation_type: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from grid_universe.plugins.movement_windy import systems

    monkeypatch.setattr(
        systems,
        "_wind_position",
        lambda world, position: Position(position.x + 1, position.y),
    )
    env = GridUniverseEnv(
        initial_state_fn=_movement_level(
            "windy",
            (1, 1),
            width=4,
            height=4,
        ),
        observation_type=observation_type,
        movement="windy",
        render_resolution=48,
    )

    obs, reward, terminated, truncated, _ = env.step(Action.DOWN)

    assert_env_observation(env, obs, observation_type)
    assert reward == 0.0
    assert not terminated
    assert not truncated
    assert env_agent_position(env) == Position(2, 2)
