from grid_universe.env import Action

from tests.integration.helpers import (
    grid,
    health_of,
    position_of,
    step_agent,
    world_from,
)


def test_portal_teleports_agent_without_chaining() -> None:
    builder = grid(5, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    first_portal = builder.add_portal((1, 0)).last_entity_id
    builder.add_portal((3, 0), pair=first_portal)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (3, 0)


def test_pushed_box_on_portal_is_teleported_but_agent_does_not_chain() -> None:
    builder = grid(6, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box((1, 0)).last_entity_id
    first_portal = builder.add_portal((2, 0)).last_entity_id
    builder.add_portal((4, 0), pair=first_portal)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (4, 0)


def test_agent_can_enter_portal_after_pushed_box_teleports_to_pair() -> None:
    builder = grid(6, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    box = builder.add_box((1, 0)).last_entity_id
    first_portal = builder.add_portal((2, 0)).last_entity_id
    builder.add_portal((4, 0), pair=first_portal)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (4, 0)

    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 0)
    assert position_of(world, box) == (4, 0)


def test_portal_jump_does_not_damage_agent_from_skipped_tile() -> None:
    builder = grid(5, 1)
    agent = builder.add_agent((0, 0), health=10).last_entity_id
    first_portal = builder.add_portal((1, 0)).last_entity_id
    builder.add_hazard((2, 0), "spikes", damage=5)
    builder.add_portal((3, 0), pair=first_portal)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (3, 0)
    assert health_of(world, agent) == 10
