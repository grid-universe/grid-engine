from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.entity import EntityID
from grid_universe.core.schedule import Schedule


@dataclass(frozen=True)
class CollectItemIntent:
    schedule: ClassVar[Schedule] = Schedule.ACTION

    collector_id: EntityID
    item_id: EntityID
