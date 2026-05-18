from grid_universe.core.query import has_component_pair
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.overlap.events import EntityOverlapped


def agent_reached_exit(world: World, reader_id: str) -> bool:
    return any(
        has_component_pair(world, event.first_id, event.second_id, Agent, Exit)
        for event in world.events.read(EntityOverlapped, reader_id)
    )
