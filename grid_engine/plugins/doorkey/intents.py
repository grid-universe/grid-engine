from dataclasses import dataclass
from typing import ClassVar

from grid_engine.core.entity import EntityID
from grid_engine.core.schedule import Schedule


@dataclass(frozen=True)
class UnlockIntent:
    schedule: ClassVar[Schedule] = Schedule.ACTION

    agent_id: EntityID
    locked_id: EntityID
    key_id: EntityID
