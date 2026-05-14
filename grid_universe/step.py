from grid_universe.actions import to_plugin_action
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.presets.default import default_app


def step(
    world: World,
    action: object,
    agent_id: int | None = None,
    *,
    in_place: bool = False,
) -> World:
    if not in_place:
        world = world.clone()

    if agent_id is None:
        agent_id = next(iter(world.components(Agent)), None)
    if agent_id is None:
        raise ValueError("World contains no agent")

    world.resources.set(AgentAction, AgentAction(to_plugin_action(action), agent_id))
    default_app().step(world)
    return world
