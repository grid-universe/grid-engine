from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.entity import EntityID
from grid_universe.core.schedule import Schedule


@dataclass(frozen=True)
class AddInventoryItemIntent:
    schedule: ClassVar[Schedule] = Schedule.CLEANUP

    entity_id: EntityID
    item_id: EntityID


@dataclass(frozen=True)
class RemoveInventoryItemIntent:
    schedule: ClassVar[Schedule] = Schedule.CLEANUP

    entity_id: EntityID
    item_id: EntityID
