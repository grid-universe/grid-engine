from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.lifecycle.systems import remove_entities_system


@dataclass(frozen=True)
class LifecyclePlugin(DeclarativePlugin):
    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec("grid.lifecycle.remove", remove_entities_system, Schedule.CLEANUP),
    )
