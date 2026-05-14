from dataclasses import dataclass

from grid_universe.core.entity import EntityID
from grid_universe.plugins.position.components import Position


@dataclass
class MoveIntent:
    entity_id: EntityID
    to_position: Position
    require_agent: bool = False


@dataclass(frozen=True)
class BlockMoveIntent:
    entity_id: EntityID
    target_position: Position


@dataclass(frozen=True)
class BypassMoveIntent:
    entity_id: EntityID


@dataclass(frozen=True)
class OverrideMoveBudgetIntent:
    value: int
