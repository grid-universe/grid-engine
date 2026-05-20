from grid_universe.env import Action
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.score.components import Cost, Reward

from tests.integration.helpers import grid, score_of, step_agent, world_from


def test_reward_and_cost_tiles_apply_only_when_not_collectible() -> None:
    builder = grid(3, 1, step_cost=2)
    agent = builder.add_agent((0, 0)).last_entity_id
    builder.add((1, 0), Reward(7))
    builder.add((1, 0), Collectible(), Reward(100))
    builder.add((2, 0), Cost(3))

    world = world_from(builder)
    world = step_agent(world, agent, Action.RIGHT)

    assert score_of(world) == 5

    world = step_agent(world, agent, Action.RIGHT)

    assert score_of(world) == 0
