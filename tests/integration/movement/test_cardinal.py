import pytest

from grid_universe.env import Action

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
    builder = grid(3, 3)
    agent = builder.add_agent((1, 1)).last_entity_id

    world = step_agent(world_from(builder), agent, action)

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
    builder = grid(3, 3)
    agent = builder.add_agent(start).last_entity_id

    world = step_agent(world_from(builder), agent, action)

    assert position_of(world, agent) == start


def test_cardinal_blocks_walls() -> None:
    builder = grid(3, 3)
    agent = builder.add_agent((1, 1)).last_entity_id
    wall = builder.add_wall((2, 1)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 1)
    assert position_of(world, wall) == (2, 1)
