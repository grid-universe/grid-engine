from grid_universe.core.world import World
from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.doorkey.events import EntityUnlocked
from grid_universe.plugins.metadata.commands import (
    publish_world_state,
)
from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState
from grid_universe.plugins.terminal.intents import WinIntent


def evaluate_unlock_objective_system(world: World) -> None:
    if not world.resources.get(UnlockObjectiveState).enabled:
        return
    unlocked = world.events.read(EntityUnlocked, "grid.objective_unlock.evaluate")
    if (unlocked or not world.components(Locked)) and not world.components(Locked):
        world.intents.emit(WinIntent())


def publish_state_system(world: World) -> None:
    if world.resources.get(UnlockObjectiveState).enabled:
        publish_world_state(world, "objective", "unlock")
