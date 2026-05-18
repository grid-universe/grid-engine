from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.intents import RemoveBlockingIntent
from grid_universe.plugins.blocking.queries import is_position_blocked_for_entity
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.movement.intents import BlockMoveIntent, MoveIntent
from grid_universe.plugins.movement.resources import MoveBypasses
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.events import PositionChanged
from grid_universe.plugins.position.resources import PositionIndex


def rebuild_occupancy_index_system(world: World) -> None:
    occupancy = world.resources.get(OccupancyIndex)
    occupancy.blockers_by_position = {}
    occupancy.bodies_by_position = {}
    blocking_components = world.components(Blocking)
    body_components = world.components(Body)
    occupancy.blocking_entity_ids = set(blocking_components)

    for position, entity_ids in world.resources.get(PositionIndex).index.items():
        for entity_id in entity_ids:
            if entity_id in blocking_components:
                occupancy.blockers_by_position.setdefault(position, set()).add(
                    entity_id
                )
            if entity_id in body_components:
                occupancy.bodies_by_position.setdefault(position, set()).add(entity_id)


def sync_occupancy_index_system(world: World) -> None:
    occupancy = world.resources.get(OccupancyIndex)
    for event in world.events.read(PositionChanged, "grid.blocking.sync"):
        _discard_entity(
            occupancy.blockers_by_position,
            event.from_position,
            event.entity_id,
        )
        _discard_entity(
            occupancy.bodies_by_position,
            event.from_position,
            event.entity_id,
        )
        if world.has(event.entity_id, Blocking):
            occupancy.blockers_by_position.setdefault(event.to_position, set()).add(
                event.entity_id
            )
        if world.has(event.entity_id, Body):
            occupancy.bodies_by_position.setdefault(event.to_position, set()).add(
                event.entity_id
            )


def block_move_intents_system(world: World) -> None:
    bypasses = world.resources.get(MoveBypasses)
    occupancy = world.resources.get(OccupancyIndex)
    moving_entities = {intent.entity_id for intent in world.intents.get(MoveIntent)}

    for intent in world.intents.get(MoveIntent):
        if intent.entity_id in bypasses.entity_ids:
            continue
        if is_position_blocked_for_entity(
            occupancy, intent.entity_id, intent.to_position, moving_entities
        ):
            world.intents.emit(BlockMoveIntent(intent.entity_id, intent.to_position))


def remove_blocking_system(world: World) -> None:
    for intent in world.intents.drain(RemoveBlockingIntent):
        position = world.get(intent.entity_id, Position)
        if position is not None:
            _discard_entity(
                world.resources.get(OccupancyIndex).blockers_by_position,
                position,
                intent.entity_id,
            )
        world.remove_component(intent.entity_id, Blocking)
        world.resources.get(OccupancyIndex).blocking_entity_ids.discard(
            intent.entity_id
        )


def remove_occupancy_for_removed_entities_system(world: World) -> None:
    occupancy = world.resources.get(OccupancyIndex)
    for intent in world.intents.get(RemoveEntityIntent):
        position = world.get(intent.entity_id, Position)
        if position is not None:
            _discard_entity(
                occupancy.blockers_by_position,
                position,
                intent.entity_id,
            )
            _discard_entity(
                occupancy.bodies_by_position,
                position,
                intent.entity_id,
            )
        occupancy.blocking_entity_ids.discard(intent.entity_id)


def _discard_entity(
    index: dict[Position, set[EntityID]],
    key: Position,
    entity_id: EntityID,
) -> None:
    entity_ids = index.get(key)
    if entity_ids is None:
        return
    entity_ids.discard(entity_id)
    if not entity_ids:
        del index[key]
