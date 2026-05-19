import pytest

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_exit,
    create_hazard,
    create_wall,
)

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


@pytest.mark.parametrize(
    ("start", "action", "expected"),
    [
        ((0, 1), Action.LEFT, (2, 1)),
        ((2, 1), Action.RIGHT, (0, 1)),
        ((1, 0), Action.UP, (1, 2)),
        ((1, 2), Action.DOWN, (1, 0)),
    ],
)
def test_wraparound_wraps_at_edges(
    start: tuple[int, int],
    action: Action,
    expected: tuple[int, int],
) -> None:
    gridstate = grid(3, 3, movement="wraparound")
    agent = create_agent()
    gridstate.add(start, agent)

    world = step_agent(world_from(gridstate), agent, action)

    assert position_of(world, agent) == expected


def test_wraparound_respects_blocked_destination_and_pushes_from_edge() -> None:
    gridstate = grid(3, 3, movement="wraparound")
    agent = create_agent()
    wall = create_wall()
    gridstate.add((0, 1), agent)
    gridstate.add((2, 1), wall)

    world = step_agent(world_from(gridstate), agent, Action.LEFT)

    assert position_of(world, agent) == (0, 1)

    gridstate = grid(3, 3, movement="wraparound")
    agent = create_agent()
    box = create_box()
    gridstate.add((0, 1), agent)
    gridstate.add((2, 1), box)

    world = step_agent(world_from(gridstate), agent, Action.LEFT)

    assert position_of(world, agent) == (2, 1)
    assert position_of(world, box) == (1, 1)


def test_wraparound_top_left_agent_pushes_top_right_box_by_moving_left() -> None:
    gridstate = grid(5, 3, movement="wraparound")
    agent = create_agent()
    box = create_box()
    gridstate.add((0, 0), agent)
    gridstate.add((4, 0), box)

    world = step_agent(world_from(gridstate), agent, Action.LEFT)

    assert position_of(world, agent) == (4, 0)
    assert position_of(world, box) == (3, 0)


def test_wraparound_exit_and_hazard_terminal_behavior() -> None:
    gridstate = grid(3, 3, movement="wraparound", objectives=("exit",))
    agent = create_agent()
    exit_tile = create_exit()
    gridstate.add((0, 1), agent)
    gridstate.add((2, 1), exit_tile)

    world = step_agent(world_from(gridstate), agent, Action.LEFT)

    assert terminal_state(world).win

    gridstate = grid(3, 3, movement="wraparound", objectives=("collect", "exit"))
    agent = create_agent(health=1)
    hazard = create_hazard("lava", damage=0, lethal=True)
    gridstate.add((0, 1), agent)
    gridstate.add((2, 1), hazard)

    world = step_agent(world_from(gridstate), agent, Action.LEFT)

    assert terminal_state(world).lose
