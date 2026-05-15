from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.clock.plugin import ClockPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_windy.resources import WindyMoveState
from grid_universe.plugins.movement_windy.systems import (
    continue_windy_moves_system,
    start_windy_moves_system,
)


@dataclass(frozen=True)
class WindyMovementPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        ClockPlugin,
        MovementPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(WindyMoveState)
        app.add_system(
            "grid.movement_windy.start_moves",
            start_windy_moves_system,
            Schedule.ACTION,
            after={"grid.movement.apply_budget_overrides"},
        )
        app.add_system(
            "grid.movement_windy.continue_moves",
            continue_windy_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        )
