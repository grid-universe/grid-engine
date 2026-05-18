from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.appearance.systems import (
    publish_state_system,
    update_direction_indicators_system,
)
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin


@dataclass(frozen=True)
class AppearancePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin, MovementPlugin)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.appearance.update_direction_indicators",
            update_direction_indicators_system,
            Schedule.FINALIZE,
        ),
        SystemSpec(
            "grid.appearance.publish_state",
            publish_state_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )
