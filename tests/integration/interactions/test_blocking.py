from grid_universe.env import Action

from tests.integration.helpers import grid, position_of, step_agent, world_from


def test_agent_and_box_targeting_same_tile_use_position_priority() -> None:
    builder = grid(4, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box((2, 0), patrol_direction="left").last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (2, 0)


def test_agent_and_box_cannot_swap_positions() -> None:
    builder = grid(2, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box(
        (1, 0), pushable=False, patrol_direction="left"
    ).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)


def test_agent_cannot_enter_box_that_fails_to_vacate_out_of_bounds() -> None:
    builder = grid(2, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box(
        (1, 0), pushable=False, patrol_direction="right"
    ).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)


def test_agent_cannot_enter_box_that_fails_to_vacate_into_wall() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box(
        (1, 0), pushable=False, patrol_direction="right"
    ).last_entity_id
    wall = builder.add_wall((2, 0)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)
    assert position_of(world, wall) == (2, 0)


def test_agent_cannot_enter_box_that_fails_to_vacate_into_body() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box(
        (1, 0), pushable=False, patrol_direction="right"
    ).last_entity_id
    monster = builder.add_monster((2, 0), damage=0).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)
    assert position_of(world, monster) == (2, 0)


def test_agent_can_push_box_onto_hazard() -> None:
    builder = grid(4, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box((1, 0)).last_entity_id
    hazard = builder.add_hazard((2, 0), "spike", damage=1).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (2, 0)
    assert position_of(world, hazard) == (2, 0)


def test_blocked_vacate_chain_keeps_agent_and_boxes_separate() -> None:
    builder = grid(4, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    first_box = builder.add_box(
        (1, 0), pushable=False, patrol_direction="right"
    ).last_entity_id
    second_box = builder.add_box(
        (2, 0), pushable=False, patrol_direction="right"
    ).last_entity_id
    wall = builder.add_wall((3, 0)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, first_box) == (1, 0)
    assert position_of(world, second_box) == (2, 0)
    assert position_of(world, wall) == (3, 0)


def test_moving_boxes_targeting_same_tile_use_left_to_right_priority() -> None:
    builder = grid(3, 2)
    agent = builder.add_agent((1, 1)).last_entity_id
    left_box = builder.add_box(
        (0, 0), pushable=False, patrol_direction="right"
    ).last_entity_id
    right_box = builder.add_box(
        (2, 0), pushable=False, patrol_direction="left"
    ).last_entity_id

    world = step_agent(world_from(builder), agent, Action.WAIT)

    assert position_of(world, left_box) == (1, 0)
    assert position_of(world, right_box) == (2, 0)


def test_moving_boxes_targeting_same_tile_use_top_to_bottom_priority() -> None:
    builder = grid(2, 3)
    agent = builder.add_agent((1, 1)).last_entity_id
    top_box = builder.add_box(
        (0, 0), pushable=False, patrol_direction="down"
    ).last_entity_id
    bottom_box = builder.add_box(
        (0, 2), pushable=False, patrol_direction="up"
    ).last_entity_id

    world = step_agent(world_from(builder), agent, Action.WAIT)

    assert position_of(world, top_box) == (0, 1)
    assert position_of(world, bottom_box) == (0, 2)


def test_moving_boxes_cannot_swap_positions() -> None:
    builder = grid(2, 2)
    agent = builder.add_agent((0, 1)).last_entity_id
    left_box = builder.add_box(
        (0, 0), pushable=False, patrol_direction="right"
    ).last_entity_id
    right_box = builder.add_box(
        (1, 0), pushable=False, patrol_direction="left"
    ).last_entity_id

    world = step_agent(world_from(builder), agent, Action.WAIT)

    assert position_of(world, left_box) == (0, 0)
    assert position_of(world, right_box) == (1, 0)


def test_pushed_moving_box_does_not_overlap_when_both_moves_are_blocked() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box((1, 0), patrol_direction="right").last_entity_id
    wall = builder.add_wall((2, 0)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert position_of(world, box) == (1, 0)
    assert position_of(world, wall) == (2, 0)
