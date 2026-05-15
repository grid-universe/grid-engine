from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.ai_path_chase.systems import (
    path_chase_system,
    publish_metadata_system,
)


@dataclass(frozen=True)
class PathChaseAIPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MetadataPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.ai_path_chase.move",
            path_chase_system,
            Schedule.ACTION,
            after={"grid.blocking.occupancy_action"},
        )
        app.add_system(
            "grid.ai_path_chase.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )
