import pytest

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_coin,
    create_exit,
)

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_push_moves_single_box_and_blocks_box_chains() -> None:
    gridstate = grid(5, 3)
    agent = create_agent()
    first_box = create_box()
    second_box = create_box()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 1), first_box)
    gridstate.add((3, 1), second_box)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 1)
    assert position_of(world, first_box) == (2, 1)
    assert position_of(world, second_box) == (3, 1)

    gridstate = grid(5, 3)
    agent = create_agent()
    first_box = create_box()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 1), first_box)
    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 1)
    assert position_of(world, first_box) == (3, 1)


@pytest.mark.parametrize(
    ("action", "agent_pos", "box_pos", "expected_box_pos"),
    [
        (Action.RIGHT, (0, 1), (1, 1), (2, 1)),
        (Action.LEFT, (2, 1), (1, 1), (0, 1)),
        (Action.DOWN, (1, 0), (1, 1), (1, 2)),
        (Action.UP, (1, 2), (1, 1), (1, 0)),
    ],
)
def test_push_moves_boxes_in_all_cardinal_directions(
    action: Action,
    agent_pos: tuple[int, int],
    box_pos: tuple[int, int],
    expected_box_pos: tuple[int, int],
) -> None:
    gridstate = grid(3, 3)
    agent = create_agent()
    box = create_box()
    gridstate.add(agent_pos, agent)
    gridstate.add(box_pos, box)

    world = step_agent(world_from(gridstate), agent, action)

    assert position_of(world, agent) == box_pos
    assert position_of(world, box) == expected_box_pos


def test_push_allows_box_onto_non_blocking_entities_without_completing_exit() -> None:
    gridstate = grid(4, 1, objectives=("exit",))
    agent = create_agent()
    box = create_box()
    coin = create_coin()
    exit_tile = create_exit()
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)
    gridstate.add((2, 0), coin)
    gridstate.add((2, 0), exit_tile)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (2, 0)
    assert position_of(world, coin) == (2, 0)
    assert position_of(world, exit_tile) == (2, 0)
    assert not terminal_state(world).win


def test_move_without_pushable_at_destination_moves_agent_only() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    gridstate.add((0, 0), agent)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
