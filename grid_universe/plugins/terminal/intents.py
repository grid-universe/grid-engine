from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.schedule import Schedule


@dataclass(frozen=True)
class WinIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    pass


@dataclass(frozen=True)
class LoseIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    pass
