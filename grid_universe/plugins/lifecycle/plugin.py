from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.lifecycle.systems import remove_entities_system
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.position.systems import (
    remove_positions_for_removed_entities_system,
)


@dataclass(frozen=True)
class LifecyclePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (PositionPlugin,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.position.remove_entities",
            remove_positions_for_removed_entities_system,
            Schedule.CLEANUP,
            before={"grid.lifecycle.remove"},
        ),
        SystemSpec("grid.lifecycle.remove", remove_entities_system, Schedule.CLEANUP),
    )
