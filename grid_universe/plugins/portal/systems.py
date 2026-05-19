from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.blocking.queries import is_position_blocked_for_entity
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.metadata.ops import (
    set_group,
)
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.overlap.messages import EntityOverlapped
from grid_universe.plugins.portal.components import Portal
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.intents import SetPositionIntent
from grid_universe.plugins.position.resources import PositionMotion

TELEPORT_READER = "grid.portal.teleport"


def teleport_overlapping_entities_system(world: World) -> None:
    teleported: set[EntityID] = set()
    for message in world.messages.read(EntityOverlapped, TELEPORT_READER):
        _teleport_pair_system(world, message.first_id, message.second_id, teleported)
        _teleport_pair_system(world, message.second_id, message.first_id, teleported)


def _teleport_pair_system(
    world: World,
    portal_id: EntityID,
    entity_id: EntityID,
    teleported: set[EntityID],
) -> None:
    portal = world.get(portal_id, Portal)
    portal_position = world.get(portal_id, Position)
    if portal is None or portal_position is None:
        return
    if entity_id in teleported or not world.has(entity_id, Body):
        return
    current = world.get(entity_id, Position)
    motion = world.resources.get(PositionMotion)
    if current != portal_position or entity_id not in motion.by_entity:
        return
    pair_position = world.get(portal.pair_entity, Position)
    if pair_position is None:
        return
    if is_position_blocked_for_entity(
        world.resources.get(OccupancyIndex), entity_id, pair_position
    ):
        return
    world.intents.emit(SetPositionIntent(entity_id, pair_position))
    teleported.add(entity_id)


def publish_metadata_system(world: World) -> None:
    for entity_id, portal in world.components(Portal).items():
        first, second = (
            (entity_id, portal.pair_entity)
            if entity_id <= portal.pair_entity
            else (portal.pair_entity, entity_id)
        )
        set_group(world, entity_id, "portal", f"{first}-{second}")
