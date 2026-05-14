from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_gravity.resources import GravityMoveState
from grid_universe.plugins.movement_gravity.systems import (
    continue_gravity_movement_system,
    start_gravity_movement_system,
)


@dataclass(frozen=True)
class GravityMovementPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MovementPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(GravityMoveState)
        app.add_system(
            "grid.movement_gravity.start",
            start_gravity_movement_system,
            Schedule.ACTION,
            after={
                "grid.blocking.occupancy_action",
                "grid.movement.apply_budget_overrides",
            },
        )
        app.add_system(
            "grid.movement_gravity.continue",
            continue_gravity_movement_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        )
