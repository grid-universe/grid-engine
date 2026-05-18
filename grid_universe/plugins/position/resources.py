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
class PositionSnapshot:
    previous: dict[EntityID, Position] = field(default_factory=dict)


@dataclass(frozen=True)
class PositionDelta:
    entity_id: EntityID
    from_position: Position
    to_position: Position
    path: tuple[Position, ...]


@dataclass
class PositionMotion:
    deltas: list[PositionDelta] = field(default_factory=list)
    by_entity: dict[EntityID, PositionDelta] = field(default_factory=dict)
    by_position: dict[Position, set[EntityID]] = field(default_factory=dict)
    by_from_position: dict[Position, set[EntityID]] = field(default_factory=dict)
    by_to_position: dict[Position, set[EntityID]] = field(default_factory=dict)
