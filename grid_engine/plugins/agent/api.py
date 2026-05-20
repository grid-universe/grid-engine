from grid_engine.core.entity import EntityID
from grid_engine.core.world import World
from grid_engine.plugins.agent.resources import AgentAction


def submit_agent_action(world: World, agent_id: EntityID, action: object) -> None:
    """Submit the action context consumed by the next app step."""
    world.resources.set(AgentAction, AgentAction(action, agent_id))


__all__ = ["submit_agent_action"]
