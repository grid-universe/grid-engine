import pytest

from grid_universe.env import Action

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
    builder = grid(3, 3, movement="wraparound")
    agent = builder.add_agent(start).last_entity_id

    world = step_agent(world_from(builder), agent, action)

    assert position_of(world, agent) == expected


def test_wraparound_respects_blocked_destination_and_pushes_from_edge() -> None:
    builder = grid(3, 3, movement="wraparound")
    agent = builder.add_agent((0, 1)).last_entity_id
    builder.add_wall((2, 1))

    world = step_agent(world_from(builder), agent, Action.LEFT)

    assert position_of(world, agent) == (0, 1)

    builder = grid(3, 3, movement="wraparound")
    agent = builder.add_agent((0, 1)).last_entity_id
    box = builder.add_box((2, 1)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.LEFT)

    assert position_of(world, agent) == (2, 1)
    assert position_of(world, box) == (1, 1)


def test_wraparound_top_left_agent_pushes_top_right_box_by_moving_left() -> None:
    builder = grid(5, 3, movement="wraparound")
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box((4, 0)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.LEFT)

    assert position_of(world, agent) == (4, 0)
    assert position_of(world, box) == (3, 0)


def test_wraparound_exit_and_hazard_terminal_behavior() -> None:
    builder = grid(3, 3, movement="wraparound", objectives=("exit",))
    agent = builder.add_agent((0, 1)).last_entity_id
    builder.add_exit((2, 1))

    world = step_agent(world_from(builder), agent, Action.LEFT)

    assert terminal_state(world).win

    builder = grid(3, 3, movement="wraparound", objectives=("collect", "exit"))
    agent = builder.add_agent((0, 1), health=1).last_entity_id
    builder.add_hazard((2, 1), "lava", damage=0, lethal=True)

    world = step_agent(world_from(builder), agent, Action.LEFT)

    assert terminal_state(world).lose
