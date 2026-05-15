from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_coin,
    create_hazard,
)

from tests.integration.helpers import (
    entity_id,
    grid,
    health_of,
    inventory_of,
    score_of,
    step_agent,
    world_from,
)


def test_damage_and_pickup_both_apply_on_same_step() -> None:
    gridstate = grid(3, 1)
    agent = create_agent(health=5)
    coin = create_coin(reward=4)
    hazard = create_hazard("spikes", damage=2)
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), coin)
    gridstate.add((0, 0), hazard)

    world = step_agent(world_from(gridstate), agent, Action.PICK_UP)

    assert health_of(world, agent) == 3
    assert entity_id(coin) in inventory_of(world, agent)
    assert score_of(world) == 4
