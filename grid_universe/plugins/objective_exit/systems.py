from grid_universe.core.query import has_component_pair
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.objective.ops import (
    register_objective_state,
)
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.objective_exit.resources import ExitObjectiveState
from grid_universe.plugins.overlap.messages import EntityOverlapped

EVALUATE_EXIT_OBJECTIVE_READER = "grid.objective_exit.evaluate"


def evaluate_exit_objective_system(world: World) -> None:
    state = world.resources.get(ExitObjectiveState)
    if not state.enabled:
        state.satisfied = False
        return
    state.satisfied = any(
        has_component_pair(world, message.first_id, message.second_id, Agent, Exit)
        for message in world.messages.read(
            EntityOverlapped, EVALUATE_EXIT_OBJECTIVE_READER
        )
    )


def publish_state_system(world: World) -> None:
    register_objective_state(world, "exit", ExitObjectiveState)
