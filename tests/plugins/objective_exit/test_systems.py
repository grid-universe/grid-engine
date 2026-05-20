from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.objective_exit.resources import ExitObjectiveState
from grid_universe.plugins.objective_exit.systems import evaluate_exit_objective_system
from grid_universe.plugins.overlap.systems import detect_overlap_system
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_exit_objective_emits_win_when_agent_reaches_exit() -> None:
    world = make_world()
    world.resources.set(ExitObjectiveState, ExitObjectiveState(enabled=True))
    add_entity(world, Position(0, 0), Agent())
    add_entity(world, Position(0, 0), Exit())
    detect_overlap_system(world)

    evaluate_exit_objective_system(world)

    assert world.resources.get(ExitObjectiveState).satisfied


def test_exit_objective_ignores_messages_when_disabled() -> None:
    world = make_world()
    world.resources.set(ExitObjectiveState, ExitObjectiveState(enabled=False))
    add_entity(world, Position(0, 0), Agent())
    add_entity(world, Position(0, 0), Exit())
    detect_overlap_system(world)

    evaluate_exit_objective_system(world)

    assert not world.resources.get(ExitObjectiveState).satisfied
