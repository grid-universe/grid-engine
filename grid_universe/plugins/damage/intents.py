from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.entity import EntityID
from grid_universe.core.schedule import Schedule


@dataclass(frozen=True)
class DamageIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    target_id: EntityID
    damager_id: EntityID
    amount: int
    lethal: bool = False


@dataclass(frozen=True)
class MitigateDamageIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    target_id: EntityID
    damager_id: EntityID
