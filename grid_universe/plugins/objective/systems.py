from grid_universe.core.world import World
from grid_universe.plugins.metadata.commands import publish_world_state
from grid_universe.plugins.objective.resources import Objectives
from grid_universe.plugins.terminal.intents import WinIntent


def publish_objectives_system(world: World) -> None:
    enabled_names = tuple(
        name
        for name, state in world.resources.get(Objectives).states.items()
        if state.enabled
    )
    if enabled_names:
        publish_world_state(world, "objectives", enabled_names)


def evaluate_objectives_system(world: World) -> None:
    enabled_states = [
        state
        for state in world.resources.get(Objectives).states.values()
        if state.enabled
    ]
    if enabled_states and all(state.satisfied for state in enabled_states):
        world.intents.emit(WinIntent())
