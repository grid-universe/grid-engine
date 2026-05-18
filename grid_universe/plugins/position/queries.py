from collections.abc import Mapping

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import GridConfig, PositionIndex


def build_position_index(
    positions: Mapping[EntityID, Position],
) -> dict[Position, list[EntityID]]:
    index: dict[Position, list[EntityID]] = {}
    for entity_id, position in positions.items():
        index.setdefault(position, []).append(entity_id)
    return index


def entities_with_components_at(
    world: World,
    position: Position,
    *component_types: type[object],
) -> list[EntityID]:
    entity_ids = world.resources.get(PositionIndex).index.get(position)
    if not entity_ids:
        return []
    if len(component_types) == 1:
        store = world.components(component_types[0])
        return [entity_id for entity_id in entity_ids if entity_id in store]
    if not component_types:
        return list(entity_ids)
    stores = [world.components(component_type) for component_type in component_types]
    return [
        entity_id
        for entity_id in entity_ids
        if all(entity_id in store for store in stores)
    ]


def in_bounds(grid: GridConfig, position: Position) -> bool:
    return 0 <= position.x < grid.width and 0 <= position.y < grid.height
