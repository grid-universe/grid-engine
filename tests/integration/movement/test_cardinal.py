import pytest

from grid_universe.env import Action
from grid_universe.gridstate.factories import create_agent, create_wall

from tests.integration.helpers import grid, position_of, step_agent, world_from


@pytest.mark.parametrize(
    ("action", "expected"),
    [
        (Action.RIGHT, (2, 1)),
        (Action.LEFT, (0, 1)),
        (Action.UP, (1, 0)),
        (Action.DOWN, (1, 2)),
    ],
)
def test_cardinal_moves_one_tile_in_each_direction(
    action: Action, expected: tuple[int, int]
) -> None:
    gridstate = grid(3, 3)
    agent = create_agent()
    gridstate.add((1, 1), agent)

    world = step_agent(world_from(gridstate), agent, action)

    assert position_of(world, agent) == expected


@pytest.mark.parametrize(
    ("start", "action"),
    [
        ((0, 1), Action.LEFT),
        ((2, 1), Action.RIGHT),
        ((1, 0), Action.UP),
        ((1, 2), Action.DOWN),
    ],
)
def test_cardinal_blocks_edges(start: tuple[int, int], action: Action) -> None:
    gridstate = grid(3, 3)
    agent = create_agent()
    gridstate.add(start, agent)

    world = step_agent(world_from(gridstate), agent, action)

    assert position_of(world, agent) == start


def test_cardinal_blocks_walls() -> None:
    gridstate = grid(3, 3)
    agent = create_agent()
    wall = create_wall()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 1), wall)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 1)
    assert position_of(world, wall) == (2, 1)
