from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.clock.systems import (
    advance_clock_system,
    publish_state_system,
)
from grid_universe.plugins.metadata.plugin import MetadataPlugin


@dataclass(frozen=True)
class ClockPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin,)

    resources: ClassVar[tuple[ResourceType, ...]] = (Clock,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec("grid.clock.advance", advance_clock_system, Schedule.STEP_END),
        SystemSpec(
            "grid.clock.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )
