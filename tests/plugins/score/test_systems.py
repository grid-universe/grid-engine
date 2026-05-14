from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.score.components import Cost, Reward
from grid_universe.plugins.score.resources import Score, StepCost
from grid_universe.plugins.score.systems import (
    collected_reward_system,
    tile_cost_system,
    tile_reward_system,
)
from grid_universe.plugins.terminal.resources import TerminalState
from tests.plugins.helpers import add_entity, make_world


def test_collected_reward_system_adds_reward_and_consumes_item() -> None:
    world = make_world()
    item_id = add_entity(world, None, Reward(10))
    world.events.emit(ItemCollected(collector_id=1, item_id=item_id))

    collected_reward_system(world)

    assert world.resources.get(Score).value == 10
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(item_id)]


def test_tile_reward_system_adds_non_collectible_rewards_at_agent_position() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    add_entity(world, Position(0, 0), Reward(10))
    add_entity(world, Position(0, 0), Reward(99), Collectible())
    world.resources.add(AgentAction(WaitAction(), agent_id))

    tile_reward_system(world)

    assert world.resources.get(Score).value == 10


def test_tile_cost_system_subtracts_step_and_tile_costs() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    add_entity(world, Position(0, 0), Cost(2))
    add_entity(world, Position(0, 0), Cost(99), Collectible())
    world.resources.set(StepCost, StepCost(amount=3))
    world.resources.add(AgentAction(WaitAction(), agent_id))

    tile_cost_system(world)

    assert world.resources.get(Score).value == -5


def test_score_systems_ignore_invalid_or_terminal_agents() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    add_entity(world, Position(0, 0), Reward(10), Cost(2))
    world.resources.add(AgentAction(WaitAction(), agent_id))
    world.resources.get(TerminalState).win = True

    tile_reward_system(world)
    tile_cost_system(world)

    assert world.resources.get(Score).value == 0
