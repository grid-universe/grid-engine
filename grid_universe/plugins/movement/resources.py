from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID
from grid_universe.plugins.position.components import Position


@dataclass
class ActiveMovementRule:
    name: str = "cardinal"


@dataclass
class MoveBudget:
    count: int = 1


@dataclass
class MoveBlocks:
    values: set[tuple[EntityID, Position]] = field(default_factory=set)


@dataclass
class MoveBypasses:
    entity_ids: set[EntityID] = field(default_factory=set)
