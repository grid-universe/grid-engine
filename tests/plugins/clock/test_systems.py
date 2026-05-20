from grid_universe.plugins.clock.messages import TurnLimitReached
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.clock.systems import advance_clock_system
from tests.plugins.helpers import make_world


def test_advance_clock_system_increments_turn() -> None:
    world = make_world()

    advance_clock_system(world)

    assert world.resources.get(Clock).turn == 1


def test_advance_clock_system_loses_at_turn_limit() -> None:
    world = make_world()
    world.resources.set(Clock, Clock(turn=1, turn_limit=2))

    advance_clock_system(world)

    assert world.messages.get(TurnLimitReached) == [TurnLimitReached(2)]
