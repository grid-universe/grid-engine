from grid_universe.actions import Action
from grid_universe.grid.convert import from_world, to_world
from grid_universe.grid.gridstate import GridState
from grid_universe.plugins.agent.components import Agent
from grid_universe.step import step as world_step


def step(
    gridstate: GridState, action: Action, agent_id: int | None = None
) -> GridState:
    world = to_world(gridstate)
    if agent_id is None:
        agent_id = next(iter(world.components(Agent)))
    return from_world(world_step(world, action, agent_id=agent_id))
