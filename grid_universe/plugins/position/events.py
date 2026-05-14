from dataclasses import dataclass

from grid_universe.core.entity import EntityID
from grid_universe.plugins.position.components import Position


@dataclass(frozen=True)
class PositionChanged:
    entity_id: EntityID
    from_position: Position
    to_position: Position
