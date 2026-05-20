from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.blocking.plugin import BlockingPlugin
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.movement.plugin import MovementPlugin
from grid_engine.plugins.position.plugin import PositionPlugin
from grid_engine.plugins.ai_path_chase.systems import (
    path_chase_system,
    publish_metadata_system,
)


class PathChaseAIPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MetadataPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.ai_path_chase.move",
            path_chase_system,
            Schedule.ACTION,
            after={"grid.blocking.occupancy_action"},
        ),
        SystemSpec(
            "grid.ai_path_chase.publish_metadata",
            publish_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )
