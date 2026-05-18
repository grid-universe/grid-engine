from grid_universe.core.world import World
from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.objective.commands import (
    register_objective_state,
)
from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState


def evaluate_unlock_objective_system(world: World) -> None:
    state = world.resources.get(UnlockObjectiveState)
    if not state.enabled:
        state.satisfied = False
        return
    state.satisfied = not world.components(Locked)


def publish_state_system(world: World) -> None:
    register_objective_state(world, "unlock", UnlockObjectiveState)
