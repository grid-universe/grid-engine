from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.lifecycle.systems import remove_entities_system


class LifecyclePlugin(DeclarativePlugin):
    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec("grid.lifecycle.remove", remove_entities_system, Schedule.CLEANUP),
    )
