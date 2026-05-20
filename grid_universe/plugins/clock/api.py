from grid_universe.core.world import World
from grid_universe.plugins.clock.resources import Clock


def set_clock(world: World, *, turn: int = 0, turn_limit: int | None = None) -> None:
    world.resources.set(Clock, Clock(turn, turn_limit))


def set_turn(world: World, turn: int) -> None:
    world.resources.get_or_add(Clock).turn = turn


def set_turn_limit(world: World, turn_limit: int | None) -> None:
    world.resources.get_or_add(Clock).turn_limit = turn_limit


__all__ = ["set_clock", "set_turn", "set_turn_limit"]
