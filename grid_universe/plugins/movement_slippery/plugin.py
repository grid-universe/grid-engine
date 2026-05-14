from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_slippery.resources import SlipperyMoveState
from grid_universe.plugins.movement_slippery.systems import (
    continue_slippery_movement_system,
    start_slippery_movement_system,
)


@dataclass(frozen=True)
class SlipperyMovementPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MovementPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(SlipperyMoveState)
        app.add_system(
            "grid.movement_slippery.start",
            start_slippery_movement_system,
            Schedule.ACTION,
            after={
                "grid.blocking.occupancy_action",
                "grid.movement.apply_budget_overrides",
            },
        )
        app.add_system(
            "grid.movement_slippery.continue",
            continue_slippery_movement_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        )
