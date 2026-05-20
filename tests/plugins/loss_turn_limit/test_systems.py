from grid_universe.plugins.clock.messages import TurnLimitReached
from grid_universe.plugins.loss_turn_limit.systems import lose_on_turn_limit_system
from grid_universe.plugins.terminal.resources import TerminalState
from tests.plugins.helpers import make_world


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
