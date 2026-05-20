from dataclasses import dataclass
from typing import ClassVar

from grid_engine.core.entity import EntityID
from grid_engine.core.schedule import Schedule
from grid_engine.plugins.position.components import Position


@dataclass
class MoveIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    entity_id: EntityID
    to_position: Position
    require_agent: bool = False


@dataclass(frozen=True)
class BlockMoveIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    entity_id: EntityID
    target_position: Position


@dataclass(frozen=True)
class BypassMoveIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    entity_id: EntityID


@dataclass(frozen=True)
class OverrideMoveBudgetIntent:
    schedule: ClassVar[Schedule] = Schedule.ACTION

    value: int


@dataclass(frozen=True)
class CancelMoveContinuationIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE
