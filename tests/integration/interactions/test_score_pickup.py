from grid_universe.env import Action
from grid_universe.gridstate.entity import Entity
from grid_universe.gridstate.factories import create_agent
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.score.components import Cost, Reward

from tests.integration.helpers import grid, score_of, step_agent, world_from


def test_reward_and_cost_tiles_apply_only_when_not_collectible() -> None:
    gridstate = grid(3, 1, step_cost=2)
    agent = create_agent()
    reward_tile = Entity(reward=Reward(7))
    cost_tile = Entity(cost=Cost(3))
    ignored_collectible_reward = Entity(collectible=Collectible(), reward=Reward(100))
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), reward_tile)
    gridstate.add((1, 0), ignored_collectible_reward)
    gridstate.add((2, 0), cost_tile)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.RIGHT)

    assert score_of(world) == 5

    world = step_agent(world, agent, Action.RIGHT)

    assert score_of(world) == 0
