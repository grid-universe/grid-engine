from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID
from grid_universe.plugins.position.components import Position

OccupantsByPosition = dict[Position, set[EntityID]]


@dataclass
class OccupancyIndex:
    blockers_by_position: OccupantsByPosition = field(default_factory=dict)
    bodies_by_position: OccupantsByPosition = field(default_factory=dict)
    blocking_entity_ids: set[EntityID] = field(default_factory=set)
