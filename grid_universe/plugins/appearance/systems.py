from grid_universe.core.world import World
from grid_universe.plugins.appearance.components import Appearance, DirectionIndicator
from grid_universe.plugins.metadata.commands import (
    publish_entity_state,
)
from grid_universe.plugins.movement.events import MoveSucceeded


def _sign(value: int) -> int:
    if value < 0:
        return -1
    if value > 0:
        return 1
    return 0


def update_direction_indicators_system(world: World) -> None:
    indicators = world.components(DirectionIndicator)
    indicators.clear()

    for event in world.events.get(MoveSucceeded):
        dx = _sign(event.to_position.x - event.from_position.x)
        dy = _sign(event.to_position.y - event.from_position.y)
        direction = (dx, dy)
        if direction == (0, 0):
            continue

        current = indicators.get(event.entity_id)
        if current is None or current.direction != direction:
            indicators[event.entity_id] = DirectionIndicator(direction=direction)
        else:
            indicators[event.entity_id] = DirectionIndicator(
                direction=direction,
                count=current.count + 1,
            )


def publish_state_system(world: World) -> None:
    for entity_id, appearance in world.components(Appearance).items():
        publish_entity_state(world, entity_id, "appearance_name", appearance.name)
