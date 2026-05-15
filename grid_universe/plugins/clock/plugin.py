from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.clock.systems import (
    advance_clock_system,
    publish_state_system,
)
from grid_universe.plugins.metadata.plugin import MetadataPlugin


@dataclass(frozen=True)
class ClockPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin,)

    def build(self, app: App) -> None:
        app.init_resource(Clock)
        app.add_system(
            "grid.clock.advance",
            advance_clock_system,
            Schedule.STEP_END,
        )
        app.add_system(
            "grid.clock.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )
