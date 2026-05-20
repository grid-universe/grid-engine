from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.ops import (
    publish_world_state,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.messages import PositionChanged
from grid_universe.plugins.position.intents import (
    RemovePositionIntent,
    SetPositionIntent,
)
from grid_universe.plugins.position.queries import build_position_index
from grid_universe.plugins.position.resources import (
    GridConfig,
    PositionIndex,
    PositionMotion,
    PositionDelta,
    PositionSnapshot,
)


def rebuild_position_index_system(world: World) -> None:
    world.resources.get(PositionIndex).index = build_position_index(
        world.components(Position)
    )


def initialize_position_system(world: World) -> None:
    rebuild_position_index_system(world)
    world.resources.get(PositionSnapshot).previous = dict(world.components(Position))
    _clear_motion(world.resources.get(PositionMotion))


def prepare_position_system(world: World) -> None:
    world.resources.get(PositionSnapshot).previous = dict(world.components(Position))
    _clear_motion(world.resources.get(PositionMotion))


def snapshot_position_system(world: World) -> None:
    world.resources.get(PositionSnapshot).previous = dict(world.components(Position))
    _clear_motion(world.resources.get(PositionMotion))


def publish_state_system(world: World) -> None:
    grid = world.resources.get(GridConfig)
    publish_world_state(world, "width", grid.width)
    publish_world_state(world, "height", grid.height)
    publish_world_state(world, "seed", grid.seed if grid.seed is not None else -1)


def apply_position_action_intents_system(world: World) -> None:
    for remove_intent in world.intents.drain(RemovePositionIntent):
        _remove_position(world, remove_intent.entity_id)


def apply_position_resolve_intents_system(world: World) -> None:
    for set_intent in world.intents.drain(SetPositionIntent):
        _set_position(world, set_intent.entity_id, set_intent.target_position)


def remove_positions_for_removed_entities_system(world: World) -> None:
    for intent in world.intents.get(RemoveEntityIntent):
        _remove_position(world, intent.entity_id)


def _set_position(world: World, entity_id: EntityID, new_position: Position) -> None:
    positions = world.components(Position)
    old_position = positions.get(entity_id)
    if old_position == new_position:
        return

    positions[entity_id] = new_position
    world.reserve_entity(entity_id)
    index = world.resources.get(PositionIndex).index
    if old_position is not None:
        old_bucket = index.get(old_position)
        if old_bucket is not None and entity_id in old_bucket:
            old_bucket.remove(entity_id)
            if not old_bucket:
                del index[old_position]
    index.setdefault(new_position, []).append(entity_id)

    if old_position is None:
        return
    message = PositionChanged(entity_id, old_position, new_position)
    _record_motion(
        world.resources.get(PositionMotion), entity_id, old_position, new_position
    )
    world.messages.emit(message)


def _remove_position(world: World, entity_id: EntityID) -> None:
    old_position = world.components(Position).pop(entity_id, None)
    if old_position is None:
        return
    index = world.resources.get(PositionIndex).index
    bucket = index.get(old_position)
    if bucket is not None and entity_id in bucket:
        bucket.remove(entity_id)
        if not bucket:
            del index[old_position]


def _clear_motion(motion: PositionMotion) -> None:
    motion.deltas.clear()
    motion.by_entity.clear()
    motion.by_position.clear()
    motion.by_from_position.clear()
    motion.by_to_position.clear()


def _record_motion(
    motion: PositionMotion,
    entity_id: EntityID,
    old_position: Position,
    new_position: Position,
) -> None:
    current = motion.by_entity.get(entity_id)
    if current is None:
        delta = PositionDelta(
            entity_id=entity_id,
            from_position=old_position,
            to_position=new_position,
            path=(new_position,),
        )
        motion.deltas.append(delta)
        motion.by_from_position.setdefault(old_position, set()).add(entity_id)
    else:
        _discard_entity(motion.by_to_position, current.to_position, entity_id)
        delta = PositionDelta(
            entity_id=entity_id,
            from_position=current.from_position,
            to_position=new_position,
            path=(*current.path, new_position),
        )
        motion.deltas[motion.deltas.index(current)] = delta

    motion.by_entity[entity_id] = delta
    motion.by_position.setdefault(new_position, set()).add(entity_id)
    motion.by_to_position.setdefault(new_position, set()).add(entity_id)


def _discard_entity(
    index: dict[Position, set[EntityID]],
    position: Position,
    entity_id: EntityID,
) -> None:
    entity_ids = index.get(position)
    if entity_ids is None:
        return
    entity_ids.discard(entity_id)
    if not entity_ids:
        del index[position]
