from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState
from grid_universe.plugins.objective_unlock.systems import (
    evaluate_unlock_objective_system,
)
from tests.plugins.helpers import add_entity, make_world


def test_unlock_objective_emits_win_when_all_locks_are_gone() -> None:
    world = make_world()
    world.resources.set(UnlockObjectiveState, UnlockObjectiveState(enabled=True))

    evaluate_unlock_objective_system(world)

    assert world.resources.get(UnlockObjectiveState).satisfied


def test_unlock_objective_waits_for_remaining_locks() -> None:
    world = make_world()
    world.resources.set(UnlockObjectiveState, UnlockObjectiveState(enabled=True))
    add_entity(world, None, Locked("red"))

    evaluate_unlock_objective_system(world)

    assert not world.resources.get(UnlockObjectiveState).satisfied
