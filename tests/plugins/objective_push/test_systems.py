from grid_universe.plugins.objective_push.components import PushGoal
from grid_universe.plugins.objective_push.resources import PushObjectiveState
from grid_universe.plugins.objective_push.systems import evaluate_push_objective_system
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.push.components import Pushable
from grid_universe.plugins.terminal.intents import WinIntent
from tests.plugins.helpers import add_entity, make_world


def test_push_objective_emits_win_when_all_pushables_are_on_goals() -> None:
    world = make_world()
    world.resources.set(PushObjectiveState, PushObjectiveState(enabled=True))
    add_entity(world, Position(0, 0), Pushable())
    add_entity(world, Position(0, 0), PushGoal())

    evaluate_push_objective_system(world)

    assert world.intents.get(WinIntent) == [WinIntent()]


def test_push_objective_waits_for_pushables_off_goals() -> None:
    world = make_world()
    world.resources.set(PushObjectiveState, PushObjectiveState(enabled=True))
    add_entity(world, Position(0, 0), Pushable())
    add_entity(world, Position(1, 0), PushGoal())

    evaluate_push_objective_system(world)

    assert world.intents.get(WinIntent) == []


def test_push_objective_waits_for_pushables_without_position() -> None:
    world = make_world()
    world.resources.set(PushObjectiveState, PushObjectiveState(enabled=True))
    add_entity(world, None, Pushable())
    add_entity(world, Position(0, 0), PushGoal())

    evaluate_push_objective_system(world)

    assert world.intents.get(WinIntent) == []
