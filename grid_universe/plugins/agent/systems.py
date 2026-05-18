from grid_universe.core.intents import StopStepIntent
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.metadata.commands import (
    publish_entity_state,
)
from grid_universe.plugins.position.components import Position


def validate_action_agent_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not world.has(context.agent_id, Agent):
        world.intents.emit(StopStepIntent())
        return
    if world.get(context.agent_id, Position) is None:
        world.intents.emit(StopStepIntent())


def publish_state_system(world: World) -> None:
    for entity_id in world.components(Agent):
        publish_entity_state(world, entity_id, "agent", True)
