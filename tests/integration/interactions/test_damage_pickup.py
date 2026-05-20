from grid_universe.env import Action

from tests.integration.helpers import (
    grid,
    health_of,
    inventory_of,
    score_of,
    step_agent,
    world_from,
)


def test_damage_and_pickup_both_apply_on_same_step() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=5).last_entity_id
    coin = builder.add_coin((0, 0), reward=4).last_entity_id
    builder.add_hazard((0, 0), "spikes", damage=2)

    world = step_agent(world_from(builder), agent, Action.PICK_UP)

    assert health_of(world, agent) == 3
    assert coin in inventory_of(world, agent)
    assert score_of(world) == 4
