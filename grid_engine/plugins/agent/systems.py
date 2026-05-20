from grid_engine.core.schedule import StopStep
from grid_engine.core.world import World
from grid_engine.plugins.agent.components import Agent
from grid_engine.plugins.agent.resources import AgentAction
from grid_engine.plugins.metadata.ops import (
    publish_entity_state,
)
from grid_engine.plugins.position.components import Position


def validate_action_agent_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not world.has(context.agent_id, Agent):
        raise StopStep()
    if world.get(context.agent_id, Position) is None:
        raise StopStep()


def publish_state_system(world: World) -> None:
    for entity_id in world.components(Agent):
        publish_entity_state(world, entity_id, "agent", True)
