from grid_universe.env import Action
from grid_universe.plugins.effect_phasing.components import Phasing
from grid_universe.plugins.position.components import Position

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    world_from,
)


def test_phasing_allows_moving_into_blocking_tiles() -> None:
    builder = grid(4, 3)
    phasing = builder.add(None, Phasing()).last_entity_id
    agent = builder.add_agent((1, 1), status=[phasing]).last_entity_id
    wall = builder.add_wall((2, 1)).last_entity_id
    box = builder.add_box((3, 1)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 1)
    assert position_of(world, wall) == (2, 1)
    assert position_of(world, box) == (3, 1)


def test_collected_phasing_powerup_allows_moving_through_wall() -> None:
    builder = grid(4, 3)
    agent = builder.add_agent((1, 1)).last_entity_id
    phasing = builder.add_phasing((1, 1), usage=1).last_entity_id
    builder.add_wall((2, 1))

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 1)
    assert world.get(phasing, Position) is None
