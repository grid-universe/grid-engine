from dataclasses import dataclass
from typing import ClassVar

from grid_engine.core.entity import EntityID
from grid_engine.core.schedule import Schedule
from grid_engine.plugins.position.components import Position


@dataclass(frozen=True)
class SetPositionIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    entity_id: EntityID
    target_position: Position


@dataclass(frozen=True)
class RemovePositionIntent:
    schedule: ClassVar[Schedule] = Schedule.ACTION

    entity_id: EntityID
