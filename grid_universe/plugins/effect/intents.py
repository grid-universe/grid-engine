from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.entity import EntityID
from grid_universe.core.schedule import Schedule


@dataclass(frozen=True)
class GrantEffectIntent:
    schedule: ClassVar[Schedule] = Schedule.ACTION

    entity_id: EntityID
    source_id: EntityID
    components: tuple[object, ...]


@dataclass(frozen=True)
class UseEffectIntent:
    schedule: ClassVar[Schedule] = Schedule.CLEANUP

    effect_id: EntityID
