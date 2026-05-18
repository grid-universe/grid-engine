from grid_universe.core.world import World
from grid_universe.plugins.clock.events import TurnLimitReached
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.metadata.commands import (
    publish_world_state,
)


def advance_clock_system(world: World) -> None:
    clock = world.resources.get(Clock)
    clock.turn += 1
    if clock.turn_limit is not None and clock.turn >= clock.turn_limit:
        world.events.emit(TurnLimitReached(clock.turn))


def publish_state_system(world: World) -> None:
    clock = world.resources.get(Clock)
    publish_world_state(world, "turn", clock.turn)
    publish_world_state(
        world, "turn_limit", clock.turn_limit if clock.turn_limit is not None else -1
    )
