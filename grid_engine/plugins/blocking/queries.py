from collections.abc import Iterable

from grid_engine.core.entity import EntityID
from grid_engine.plugins.blocking.resources import OccupancyIndex
from grid_engine.plugins.position.components import Position


def is_position_blocked_for_entity(
    occupancy: OccupancyIndex,
    entity_id: EntityID,
    position: Position,
    ignored_entity_ids: Iterable[EntityID] = (),
) -> bool:
    ignored = {entity_id, *ignored_entity_ids}
    if occupancy.blockers_by_position.get(position, set()) - ignored:
        return True
    return entity_id in occupancy.blocking_entity_ids and bool(
        occupancy.bodies_by_position.get(position, set()) - ignored
    )
