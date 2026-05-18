from grid_universe.core.world import World
from grid_universe.plugins.objective.commands import (
    register_objective_state,
)
from grid_universe.plugins.objective_exit.queries import agent_reached_exit
from grid_universe.plugins.objective_exit.resources import ExitObjectiveState


def evaluate_exit_objective_system(world: World) -> None:
    state = world.resources.get(ExitObjectiveState)
    if not state.enabled:
        state.satisfied = False
        return
    state.satisfied = agent_reached_exit(world, "grid.objective_exit.evaluate")


def publish_state_system(world: World) -> None:
    register_objective_state(world, "exit", ExitObjectiveState)
