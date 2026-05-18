from grid_universe.env import Action
from grid_universe.gridstate.entity import Entity
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_phasing_effect,
    create_wall,
)
from grid_universe.plugins.effect_phasing.components import Phasing
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.effect.components import Status

from tests.integration.helpers import (
    entity_id,
    grid,
    position_of,
    step_agent,
    world_from,
)


def test_phasing_allows_moving_into_blocking_tiles() -> None:
    gridstate = grid(4, 3)
    agent = create_agent()
    agent.status = Status(set())
    agent.status_list.append(Entity(phasing=Phasing()))
    wall = create_wall()
    box = create_box()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 1), wall)
    gridstate.add((3, 1), box)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 1)
    assert position_of(world, wall) == (2, 1)
    assert position_of(world, box) == (3, 1)


def test_collected_phasing_powerup_allows_moving_through_wall() -> None:
    gridstate = grid(4, 3)
    agent = create_agent()
    phasing = create_phasing_effect(usage=1)
    wall = create_wall()
    gridstate.add((1, 1), agent)
    gridstate.add((1, 1), phasing)
    gridstate.add((2, 1), wall)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 1)
    assert world.get(entity_id(phasing), Position) is None
