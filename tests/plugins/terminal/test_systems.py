import pytest

from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.core.schedule import StopStep
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.clock.messages import TurnLimitReached
from grid_universe.plugins.damage.components import Dead
from grid_universe.plugins.damage.messages import EntityDied
from grid_universe.plugins.movement.intents import CancelMoveContinuationIntent
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.terminal.intents import LoseIntent, WinIntent
from grid_universe.plugins.terminal.resources import TerminalState
from grid_universe.plugins.terminal.systems import (
    apply_terminal_intents_system,
    guard_terminal_step_system,
    lose_on_agent_died_system,
    lose_on_turn_limit_system,
)
from tests.plugins.helpers import add_entity, make_world


def test_lose_on_agent_died_system_emits_lose_intent_for_agent_death() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    world.resources.add(AgentAction(WaitAction(), agent_id))
    world.messages.emit(EntityDied(agent_id))

    lose_on_agent_died_system(world)

    assert world.intents.get(LoseIntent) == [LoseIntent()]


def test_lose_on_agent_died_system_ignores_non_agent_deaths() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    other_id = add_entity(world, Position(1, 0), Dead())
    world.resources.add(AgentAction(WaitAction(), agent_id))
    world.messages.emit(EntityDied(other_id))

    lose_on_agent_died_system(world)

    assert world.intents.get(LoseIntent) == []


def test_lose_on_turn_limit_system_marks_loss() -> None:
    world = make_world()
    world.messages.emit(TurnLimitReached(10))

    lose_on_turn_limit_system(world)

    assert world.resources.get(TerminalState).lose


def test_lose_on_turn_limit_system_ignores_winning_worlds() -> None:
    world = make_world()
    world.resources.get(TerminalState).win = True
    world.messages.emit(TurnLimitReached(10))

    lose_on_turn_limit_system(world)

    assert not world.resources.get(TerminalState).lose


def test_guard_terminal_step_system_stops_existing_terminal_world() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    world.resources.add(AgentAction(WaitAction(), agent_id))
    world.resources.get(TerminalState).win = True

    with pytest.raises(StopStep):
        guard_terminal_step_system(world)


def test_guard_terminal_step_system_marks_dead_agent_loss_and_stops() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent(), Dead())
    world.resources.add(AgentAction(WaitAction(), agent_id))

    with pytest.raises(StopStep):
        guard_terminal_step_system(world)

    assert world.resources.get(TerminalState).lose


def test_apply_terminal_intents_system_updates_terminal_state() -> None:
    world = make_world()
    world.intents.emit(WinIntent())

    apply_terminal_intents_system(world)

    assert world.resources.get(TerminalState).win
    assert world.intents.get(CancelMoveContinuationIntent) == [
        CancelMoveContinuationIntent()
    ]


def test_apply_terminal_intents_system_prefers_loss_over_win() -> None:
    world = make_world()
    world.intents.emit(WinIntent())
    world.intents.emit(LoseIntent())

    apply_terminal_intents_system(world)

    assert world.resources.get(TerminalState).lose
    assert not world.resources.get(TerminalState).win
    assert world.intents.get(CancelMoveContinuationIntent) == [
        CancelMoveContinuationIntent()
    ]
