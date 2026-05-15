from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.appearance.systems import (
    publish_state_system,
    update_direction_indicators_system,
)
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin


@dataclass(frozen=True)
class AppearancePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin, MovementPlugin)

    def build(self, app: App) -> None:
        app.add_system(
            "grid.appearance.update_direction_indicators",
            update_direction_indicators_system,
            Schedule.FINALIZE,
        )
        app.add_system(
            "grid.appearance.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )
