from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.appearance.systems import (
    publish_state_system,
    update_direction_indicators_system,
)
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.movement.plugin import MovementPlugin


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
