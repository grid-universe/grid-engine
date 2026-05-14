from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_wraparound.resources import WraparoundMoveState
from grid_universe.plugins.movement_wraparound.systems import (
    continue_wraparound_movement_system,
    start_wraparound_movement_system,
)


@dataclass(frozen=True)
class WraparoundMovementPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MovementPlugin,)

    def build(self, app: App) -> None:
        app.init_resource(WraparoundMoveState)
        app.add_system(
            "grid.movement_wraparound.start",
            start_wraparound_movement_system,
            Schedule.ACTION,
            after={"grid.movement.apply_budget_overrides"},
        )
        app.add_system(
            "grid.movement_wraparound.continue",
            continue_wraparound_movement_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        )
