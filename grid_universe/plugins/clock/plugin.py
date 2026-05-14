from dataclasses import dataclass

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.clock.systems import advance_clock_system
from grid_universe.plugins.clock.resources import Clock


@dataclass(frozen=True)
class ClockPlugin(Plugin):
    def build(self, app: App) -> None:
        app.init_resource(Clock)
        app.add_system(
            "grid.clock.advance",
            advance_clock_system,
            Schedule.AFTER_STEP,
        )
