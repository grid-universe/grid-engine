from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.entity import EntityID
from grid_universe.core.schedule import Schedule


@dataclass(frozen=True)
class RemoveBlockingIntent:
    schedule: ClassVar[Schedule] = Schedule.CLEANUP

    entity_id: EntityID
