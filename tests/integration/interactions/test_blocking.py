from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_hazard,
    create_monster,
    create_wall,
)

from tests.integration.helpers import grid, position_of, step_agent, world_from


def test_agent_and_box_targeting_same_tile_use_position_priority() -> None:
    gridstate = grid(4, 1)
    agent = create_agent()
    box = create_box(patrol_direction="left")
    gridstate.add((0, 0), agent)
    gridstate.add((2, 0), box)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (2, 0)


def test_agent_and_box_cannot_swap_positions() -> None:
    gridstate = grid(2, 1)
    agent = create_agent()
    box = create_box(pushable=False, patrol_direction="left")
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)


def test_agent_cannot_enter_box_that_fails_to_vacate_out_of_bounds() -> None:
    gridstate = grid(2, 1)
    agent = create_agent()
    box = create_box(pushable=False, patrol_direction="right")
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)


def test_agent_cannot_enter_box_that_fails_to_vacate_into_wall() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    box = create_box(pushable=False, patrol_direction="right")
    wall = create_wall()
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)
    gridstate.add((2, 0), wall)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)
    assert position_of(world, wall) == (2, 0)


def test_agent_cannot_enter_box_that_fails_to_vacate_into_body() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    box = create_box(pushable=False, patrol_direction="right")
    monster = create_monster(damage=0)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)
    gridstate.add((2, 0), monster)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)
    assert position_of(world, monster) == (2, 0)


def test_agent_can_push_box_onto_hazard() -> None:
    gridstate = grid(4, 1)
    agent = create_agent()
    box = create_box()
    hazard = create_hazard("spike", damage=1)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)
    gridstate.add((2, 0), hazard)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (2, 0)
    assert position_of(world, hazard) == (2, 0)


def test_blocked_vacate_chain_keeps_agent_and_boxes_separate() -> None:
    gridstate = grid(4, 1)
    agent = create_agent()
    first_box = create_box(pushable=False, patrol_direction="right")
    second_box = create_box(pushable=False, patrol_direction="right")
    wall = create_wall()
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), first_box)
    gridstate.add((2, 0), second_box)
    gridstate.add((3, 0), wall)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, first_box) == (1, 0)
    assert position_of(world, second_box) == (2, 0)
    assert position_of(world, wall) == (3, 0)


def test_moving_boxes_targeting_same_tile_use_left_to_right_priority() -> None:
    gridstate = grid(3, 2)
    agent = create_agent()
    left_box = create_box(pushable=False, patrol_direction="right")
    right_box = create_box(pushable=False, patrol_direction="left")
    gridstate.add((1, 1), agent)
    gridstate.add((0, 0), left_box)
    gridstate.add((2, 0), right_box)

    world = step_agent(world_from(gridstate), agent, Action.WAIT)

    assert position_of(world, left_box) == (1, 0)
    assert position_of(world, right_box) == (2, 0)


def test_moving_boxes_targeting_same_tile_use_top_to_bottom_priority() -> None:
    gridstate = grid(2, 3)
    agent = create_agent()
    top_box = create_box(pushable=False, patrol_direction="down")
    bottom_box = create_box(pushable=False, patrol_direction="up")
    gridstate.add((1, 1), agent)
    gridstate.add((0, 0), top_box)
    gridstate.add((0, 2), bottom_box)

    world = step_agent(world_from(gridstate), agent, Action.WAIT)

    assert position_of(world, top_box) == (0, 1)
    assert position_of(world, bottom_box) == (0, 2)


def test_moving_boxes_cannot_swap_positions() -> None:
    gridstate = grid(2, 2)
    agent = create_agent()
    left_box = create_box(pushable=False, patrol_direction="right")
    right_box = create_box(pushable=False, patrol_direction="left")
    gridstate.add((0, 1), agent)
    gridstate.add((0, 0), left_box)
    gridstate.add((1, 0), right_box)

    world = step_agent(world_from(gridstate), agent, Action.WAIT)

    assert position_of(world, left_box) == (0, 0)
    assert position_of(world, right_box) == (1, 0)


def test_pushed_moving_box_does_not_overlap_when_both_moves_are_blocked() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    box = create_box(patrol_direction="right")
    wall = create_wall()
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)
    gridstate.add((2, 0), wall)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)
    assert position_of(world, wall) == (2, 0)
