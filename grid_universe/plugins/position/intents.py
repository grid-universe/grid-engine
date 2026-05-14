from dataclasses import dataclass

from grid_universe.core.entity import EntityID
from grid_universe.plugins.position.components import Position


@dataclass(frozen=True)
class SetPositionIntent:
    entity_id: EntityID
    target_position: Position


@dataclass(frozen=True)
class RemovePositionIntent:
    entity_id: EntityID
