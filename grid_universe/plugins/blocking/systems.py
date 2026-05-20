from collections import defaultdict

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
from grid_universe.plugins.position.messages import PositionChanged
from grid_universe.plugins.position.queries import in_bounds
from grid_universe.plugins.position.resources import GridConfig, PositionIndex

MoveKey = tuple[EntityID, Position]
SYNC_OCCUPANCY_READER = "grid.blocking.sync"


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
    for message in world.messages.read(PositionChanged, SYNC_OCCUPANCY_READER):
        _discard_entity(
            occupancy.blockers_by_position,
            message.from_position,
            message.entity_id,
        )
        _discard_entity(
            occupancy.bodies_by_position,
            message.from_position,
            message.entity_id,
        )
        if world.has(message.entity_id, Blocking):
            occupancy.blockers_by_position.setdefault(message.to_position, set()).add(
                message.entity_id
            )
        if world.has(message.entity_id, Body):
            occupancy.bodies_by_position.setdefault(message.to_position, set()).add(
                message.entity_id
            )


def block_move_intents_system(world: World) -> None:
    move_intents = world.intents.get(MoveIntent)
    bypassed_entity_ids = world.resources.get(MoveBypasses).entity_ids
    occupancy = world.resources.get(OccupancyIndex)
    position_index = world.resources.get(PositionIndex)
    positions = world.components(Position)
    grid = world.resources.get(GridConfig)

    active_intents = [
        intent for intent in move_intents if intent.entity_id not in bypassed_entity_ids
    ]
    active_entity_ids = {intent.entity_id for intent in active_intents}
    moves_by_entity: dict[EntityID, list[MoveIntent]] = defaultdict(list)
    for intent in move_intents:
        moves_by_entity[intent.entity_id].append(intent)

    blocked_moves: set[MoveKey] = {
        _move_key(intent)
        for intent in move_intents
        if not in_bounds(grid, intent.to_position)
    }

    while True:
        previous_count = len(blocked_moves)

        intents_by_target: dict[Position, list[MoveIntent]] = defaultdict(list)
        for intent in active_intents:
            key = _move_key(intent)
            if key not in blocked_moves:
                intents_by_target[intent.to_position].append(intent)

        for target_intents in intents_by_target.values():
            entity_ids = {intent.entity_id for intent in target_intents}
            if len(entity_ids) < 2 or occupancy.blocking_entity_ids.isdisjoint(
                entity_ids
            ):
                continue
            winner = min(
                target_intents,
                key=lambda intent: _position_priority(positions, intent.entity_id),
            )
            winner_key = _move_key(winner)
            blocked_moves.update(
                _move_key(intent)
                for intent in target_intents
                if _move_key(intent) != winner_key
            )

        for intent in active_intents:
            key = _move_key(intent)
            if key in blocked_moves:
                continue
            from_position = positions[intent.entity_id]
            for entity_id in position_index.index.get(intent.to_position, ()):
                if entity_id not in active_entity_ids or entity_id == intent.entity_id:
                    continue
                if occupancy.blocking_entity_ids.isdisjoint(
                    {intent.entity_id, entity_id}
                ):
                    continue
                for other_intent in moves_by_entity[entity_id]:
                    other_key = _move_key(other_intent)
                    if (
                        other_key not in blocked_moves
                        and other_intent.to_position == from_position
                    ):
                        blocked_moves.update({key, other_key})

        for intent in active_intents:
            key = _move_key(intent)
            if key in blocked_moves:
                continue
            vacating_entities = {
                entity_id
                for entity_id in position_index.index.get(intent.to_position, ())
                if any(
                    entity_intent.to_position != intent.to_position
                    and _move_key(entity_intent) not in blocked_moves
                    for entity_intent in moves_by_entity.get(entity_id, ())
                )
            }
            if is_position_blocked_for_entity(
                occupancy, intent.entity_id, intent.to_position, vacating_entities
            ):
                blocked_moves.add(key)

        if len(blocked_moves) == previous_count:
            break

    for intent in active_intents:
        if _move_key(intent) in blocked_moves:
            world.intents.emit(BlockMoveIntent(intent.entity_id, intent.to_position))


def _move_key(intent: MoveIntent) -> MoveKey:
    return intent.entity_id, intent.to_position


def _position_priority(
    positions: dict[EntityID, Position], entity_id: EntityID
) -> tuple[int, int, EntityID]:
    position = positions[entity_id]
    return (position.y, position.x, entity_id)


def remove_blocking_system(world: World) -> None:
    for intent in world.intents.drain(RemoveBlockingIntent):
        position = world.get(intent.entity_id, Position)
        if position is not None:
            _discard_entity(
                world.resources.get(OccupancyIndex).blockers_by_position,
                position,
                intent.entity_id,
            )
        world.commands.remove_component(intent.entity_id, Blocking)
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
