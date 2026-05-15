from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_cardinal.resources import CardinalMoveState
from grid_universe.plugins.movement_cardinal.systems import (
    continue_cardinal_moves_system,
    start_cardinal_moves_system,
)


@dataclass(frozen=True)
class CardinalMovementPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MovementPlugin,)

    def build(self, app: App) -> None:
        app.init_resource(CardinalMoveState)
        app.add_system(
            "grid.movement_cardinal.start_moves",
            start_cardinal_moves_system,
            Schedule.ACTION,
            after={"grid.movement.apply_budget_overrides"},
        )
        app.add_system(
            "grid.movement_cardinal.continue_moves",
            continue_cardinal_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        )
