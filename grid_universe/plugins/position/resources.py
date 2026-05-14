from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID
from grid_universe.plugins.position.components import Position

PositionBuckets = dict[Position, list[EntityID]]


@dataclass
class GridConfig:
    width: int
    height: int
    seed: int | None = None


@dataclass
class PositionIndex:
    index: PositionBuckets = field(default_factory=dict)


@dataclass
class PositionHistory:
    previous: dict[EntityID, Position] = field(default_factory=dict)
    traversed: dict[Position, set[EntityID]] = field(default_factory=dict)
