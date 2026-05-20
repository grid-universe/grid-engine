from typing import ClassVar

from grid_engine.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.clock.resources import Clock
from grid_engine.plugins.clock.systems import (
    advance_clock_system,
    publish_state_system,
)
from grid_engine.plugins.metadata.plugin import MetadataPlugin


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
