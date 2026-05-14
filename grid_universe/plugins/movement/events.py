from dataclasses import dataclass

from grid_universe.core.entity import EntityID
from grid_universe.plugins.position.components import Position


@dataclass(frozen=True)
class MoveSucceeded:
    entity_id: EntityID
    from_position: Position
    to_position: Position


@dataclass(frozen=True)
class MoveBlocked:
    entity_id: EntityID
    from_position: Position
    target_position: Position
