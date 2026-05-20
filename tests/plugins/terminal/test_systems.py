import pytest

from grid_universe.core.schedule import StopStep
from grid_universe.plugins.movement.intents import CancelMoveContinuationIntent
from grid_universe.plugins.terminal.intents import LoseIntent, WinIntent
from grid_universe.plugins.terminal.resources import TerminalState
from grid_universe.plugins.terminal.systems import (
    apply_terminal_intents_system,
    guard_terminal_step_system,
)
from tests.plugins.helpers import make_world


def test_guard_terminal_step_system_stops_existing_terminal_world() -> None:
    world = make_world()
    world.resources.get(TerminalState).win = True

    with pytest.raises(StopStep):
        guard_terminal_step_system(world)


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
