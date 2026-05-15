from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.commands import publish_world_state
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.events import PositionChanged
from grid_universe.plugins.position.intents import (
    RemovePositionIntent,
    SetPositionIntent,
)
from grid_universe.plugins.position.queries import build_position_index
from grid_universe.plugins.position.resources import (
    GridConfig,
    PositionHistory,
    PositionIndex,
)


def _ensure_position_resources(world: World) -> None:
    world.resources.get(PositionIndex).index = build_position_index(
        world.components(Position)
    )


def prepare_position_system(world: World) -> None:
    _ensure_position_resources(world)
    history = world.resources.get(PositionHistory)
    history.previous = dict(world.components(Position))
    history.traversed.clear()


def snapshot_position_system(world: World) -> None:
    history = world.resources.get(PositionHistory)
    history.previous = dict(world.components(Position))
    history.traversed.clear()


def publish_state_system(world: World) -> None:
    if not world.resources.has(GridConfig):
        return
    grid = world.resources.get(GridConfig)
    publish_world_state(world, "width", grid.width)
    publish_world_state(world, "height", grid.height)
    publish_world_state(world, "seed", grid.seed if grid.seed is not None else -1)


def apply_position_intents_system(world: World) -> None:
    for remove_intent in world.intents.drain(RemovePositionIntent):
        _remove_position(world, remove_intent.entity_id)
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
    event = PositionChanged(entity_id, old_position, new_position)
    history = world.resources.get(PositionHistory)
    history.traversed.setdefault(new_position, set()).add(entity_id)
    world.events.emit(event)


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
