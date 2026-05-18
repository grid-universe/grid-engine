from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.metadata.commands import add_tag
from grid_universe.plugins.metadata.commands import (
    publish_entity_state,
    publish_entity_state_default,
    publish_world_state,
)
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.events import PositionChanged
from grid_universe.plugins.position.queries import entities_with_components_at
from grid_universe.plugins.score.components import Cost, Reward
from grid_universe.plugins.score.resources import Score, StepCost
from grid_universe.plugins.terminal.resources import TerminalState


def collected_reward_system(world: World) -> None:
    for event in world.events.read(ItemCollected, "grid.score.collected_reward"):
        reward = world.get(event.item_id, Reward)
        if reward is not None:
            world.resources.get(Score).value += reward.amount


def tile_reward_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not _is_valid_agent(world, context.agent_id) or _is_terminal_world(world):
        return
    position = _agent_score_position(world, context.agent_id)
    reward_ids = [
        entity_id
        for entity_id in entities_with_components_at(world, position, Reward)
        if not world.has(entity_id, Collectible)
    ]
    world.resources.get(Score).value += sum(
        world.components(Reward)[entity_id].amount for entity_id in reward_ids
    )


def tile_cost_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not _is_valid_agent(world, context.agent_id) or _is_terminal_world(world):
        return
    position = _agent_score_position(world, context.agent_id)
    cost_ids = [
        entity_id
        for entity_id in entities_with_components_at(world, position, Cost)
        if not world.has(entity_id, Collectible)
    ]
    step_cost = world.resources.get(StepCost).amount
    if step_cost == 0 and not cost_ids:
        return
    world.resources.get(Score).value -= step_cost + sum(
        world.components(Cost)[entity_id].amount for entity_id in cost_ids
    )


def _is_valid_agent(world: World, agent_id: int) -> bool:
    return world.has(agent_id, Agent) and world.get(agent_id, Position) is not None


def _agent_score_position(world: World, agent_id: EntityID) -> Position:
    for event in reversed(
        world.events.read(PositionChanged, "grid.score.agent_position")
    ):
        if event.entity_id == agent_id:
            return event.to_position
    position = world.get(agent_id, Position)
    assert position is not None
    return position


def _is_terminal_world(world: World) -> bool:
    terminal = world.resources.get(TerminalState)
    return terminal.win or terminal.lose


def publish_state_system(world: World) -> None:
    publish_world_state(world, "score", world.resources.get(Score).value)


def publish_reward_metadata_system(world: World) -> None:
    for entity_id in world.components(Reward):
        add_tag(world, entity_id, "reward")
        publish_entity_state(world, entity_id, "reward", True)
        publish_entity_state_default(world, entity_id, "item_type", "coin")


def publish_metadata_system(world: World) -> None:
    publish_state_system(world)
    publish_reward_metadata_system(world)
