from grid_universe.plugins.metadata.resources import WorldPublishedState
from grid_universe.plugins.objective.resources import Objectives
from grid_universe.plugins.objective.systems import (
    evaluate_objectives_system,
    publish_objectives_system,
)
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.objective_exit.resources import ExitObjectiveState
from grid_universe.plugins.terminal.intents import WinIntent
from tests.plugins.helpers import make_world


def test_evaluate_objectives_emits_win_when_all_enabled_states_are_satisfied() -> None:
    world = make_world()
    collect = CollectObjectiveState(enabled=True, satisfied=True)
    exit_state = ExitObjectiveState(enabled=True, satisfied=True)
    world.resources.set(CollectObjectiveState, collect)
    world.resources.set(ExitObjectiveState, exit_state)
    world.resources.get(Objectives).states.update(
        {"collect": collect, "exit": exit_state}
    )

    evaluate_objectives_system(world)

    assert world.intents.get(WinIntent) == [WinIntent()]


def test_evaluate_objectives_waits_for_every_enabled_state() -> None:
    world = make_world()
    collect = CollectObjectiveState(enabled=True, satisfied=True)
    exit_state = ExitObjectiveState(enabled=True, satisfied=False)
    world.resources.set(CollectObjectiveState, collect)
    world.resources.set(ExitObjectiveState, exit_state)
    world.resources.get(Objectives).states.update(
        {"collect": collect, "exit": exit_state}
    )

    evaluate_objectives_system(world)

    assert world.intents.get(WinIntent) == []


def test_evaluate_objectives_ignores_disabled_states() -> None:
    world = make_world()
    collect = CollectObjectiveState(enabled=True, satisfied=True)
    exit_state = ExitObjectiveState(enabled=False, satisfied=False)
    world.resources.set(CollectObjectiveState, collect)
    world.resources.set(ExitObjectiveState, exit_state)
    world.resources.get(Objectives).states.update(
        {"collect": collect, "exit": exit_state}
    )

    evaluate_objectives_system(world)

    assert world.intents.get(WinIntent) == [WinIntent()]


def test_evaluate_objectives_requires_at_least_one_enabled_state() -> None:
    world = make_world()

    evaluate_objectives_system(world)

    assert world.intents.get(WinIntent) == []


def test_publish_objectives_system_publishes_enabled_objective_names() -> None:
    world = make_world()
    world.resources.add(WorldPublishedState())
    world.resources.get(Objectives).states.update(
        {
            "collect": CollectObjectiveState(enabled=True),
            "exit": ExitObjectiveState(enabled=True),
        }
    )

    publish_objectives_system(world)

    assert world.resources.get(WorldPublishedState).values["objectives"] == (
        "collect",
        "exit",
    )
