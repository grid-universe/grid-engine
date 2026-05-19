from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_hazard,
    create_portal,
)

from tests.integration.helpers import (
    grid,
    health_of,
    position_of,
    step_agent,
    world_from,
)


def test_portal_teleports_agent_without_chaining() -> None:
    gridstate = grid(5, 1)
    agent = create_agent()
    first_portal = create_portal()
    second_portal = create_portal(pair=first_portal)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), first_portal)
    gridstate.add((3, 0), second_portal)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (3, 0)


def test_pushed_box_on_portal_is_teleported_but_agent_does_not_chain() -> None:
    gridstate = grid(6, 1)
    agent = create_agent()
    box = create_box()
    first_portal = create_portal()
    second_portal = create_portal(pair=first_portal)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)
    gridstate.add((2, 0), first_portal)
    gridstate.add((4, 0), second_portal)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (4, 0)


def test_agent_can_enter_portal_after_pushed_box_teleports_to_pair() -> None:
    gridstate = grid(6, 1)
    agent = create_agent()
    box = create_box()
    first_portal = create_portal()
    second_portal = create_portal(pair=first_portal)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), box)
    gridstate.add((2, 0), first_portal)
    gridstate.add((4, 0), second_portal)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert position_of(world, box) == (4, 0)

    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 0)
    assert position_of(world, box) == (4, 0)


def test_portal_jump_does_not_damage_agent_from_skipped_tile() -> None:
    gridstate = grid(5, 1)
    agent = create_agent(health=10)
    first_portal = create_portal()
    second_portal = create_portal(pair=first_portal)
    hazard = create_hazard("spikes", damage=5)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), first_portal)
    gridstate.add((2, 0), hazard)
    gridstate.add((3, 0), second_portal)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (3, 0)
    assert health_of(world, agent) == 10
