from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.doorkey.events import EntityUnlocked
from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState
from grid_universe.plugins.objective_unlock.systems import (
    evaluate_unlock_objective_system,
)
from grid_universe.plugins.terminal.intents import WinIntent
from tests.plugins.helpers import add_entity, make_world


def test_unlock_objective_emits_win_when_all_locks_are_gone() -> None:
    world = make_world()
    world.resources.set(UnlockObjectiveState, UnlockObjectiveState(enabled=True))
    world.events.emit(EntityUnlocked(entity_id=1, key_id=2))

    evaluate_unlock_objective_system(world)

    assert world.intents.get(WinIntent) == [WinIntent()]


def test_unlock_objective_waits_for_remaining_locks() -> None:
    world = make_world()
    world.resources.set(UnlockObjectiveState, UnlockObjectiveState(enabled=True))
    add_entity(world, None, Locked("red"))
    world.events.emit(EntityUnlocked(entity_id=1, key_id=2))

    evaluate_unlock_objective_system(world)

    assert world.intents.get(WinIntent) == []
