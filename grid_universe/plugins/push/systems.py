from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.blocking.queries import is_position_blocked_for_entity
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.metadata.commands import (
    add_tag,
)
from grid_universe.plugins.movement.intents import BlockMoveIntent, MoveIntent
from grid_universe.plugins.movement.resources import ActiveMovementRule
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import (
    entities_with_components_at,
    in_bounds,
)
from grid_universe.plugins.position.resources import (
    GridConfig,
)
from grid_universe.plugins.push.components import Pushable


def _destination(world: World, current: Position, target: Position) -> Position | None:
    dx = target.x - current.x
    dy = target.y - current.y
    x = target.x + dx
    y = target.y + dy
    movement = world.resources.get(ActiveMovementRule)
    if movement.name == "wraparound":
        grid = world.resources.get(GridConfig)
        return Position(x % grid.width, y % grid.height)
    position = Position(x, y)
    return position if in_bounds(world.resources.get(GridConfig), position) else None


def _push(world: World, entity_id: EntityID, next_position: Position) -> None:
    current = world.get(entity_id, Position)
    if current is None:
        return
    pushable_ids = entities_with_components_at(world, next_position, Pushable)
    if not pushable_ids:
        return
    push_to = _destination(world, current, next_position)
    if push_to is None:
        _block_move(world, entity_id, next_position)
        return
    if is_position_blocked_for_entity(
        world.resources.get(OccupancyIndex), pushable_ids[0], push_to
    ):
        _block_move(world, entity_id, next_position)
        return
    for pushable_id in pushable_ids:
        world.intents.emit(MoveIntent(pushable_id, push_to))


def collect_push_intents_system(world: World) -> None:
    for intent in world.intents.get(MoveIntent):
        _push(world, intent.entity_id, intent.to_position)


def _block_move(world: World, entity_id: EntityID, position: Position) -> None:
    world.intents.emit(BlockMoveIntent(entity_id, position))


def publish_metadata_system(world: World) -> None:
    for entity_id in world.components(Pushable):
        add_tag(world, entity_id, "pushable")
