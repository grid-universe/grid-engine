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
    return [
        entity_id
        for entity_id in world.resources.get(PositionIndex).index.get(position, ())
        if all(
            world.has(entity_id, component_type) for component_type in component_types
        )
    ]


def in_bounds(grid: GridConfig, position: Position) -> bool:
    return 0 <= position.x < grid.width and 0 <= position.y < grid.height
