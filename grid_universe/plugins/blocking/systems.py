from grid_universe.core.world import World
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.intents import RemoveBlockingIntent
from grid_universe.plugins.blocking.queries import is_position_blocked_for_entity
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.movement.intents import BlockMoveIntent, MoveIntent
from grid_universe.plugins.movement.resources import MoveBypasses
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.position.resources import PositionIndex


def rebuild_occupancy_index_system(world: World) -> None:
    occupancy = world.resources.get(OccupancyIndex)
    occupancy.blockers_by_position = {}
    occupancy.bodies_by_position = {}
    occupancy.blocking_entity_ids = set(world.components(Blocking))

    for position, entity_ids in world.resources.get(PositionIndex).index.items():
        for entity_id in entity_ids:
            if world.has(entity_id, Blocking):
                occupancy.blockers_by_position.setdefault(position, set()).add(
                    entity_id
                )
            if world.has(entity_id, Body):
                occupancy.bodies_by_position.setdefault(position, set()).add(entity_id)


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
        world.remove_component(intent.entity_id, Blocking)
