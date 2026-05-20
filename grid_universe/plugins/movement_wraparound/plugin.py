from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.movement.api import configure_active_movement
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_wraparound.resources import WraparoundMoveState
from grid_universe.plugins.movement_wraparound.systems import (
    continue_wraparound_moves_system,
    start_wraparound_moves_system,
)
from grid_universe.plugins.position.plugin import PositionPlugin


class WraparoundMovementPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MovementPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (WraparoundMoveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.movement_wraparound.start_moves",
            start_wraparound_moves_system,
            Schedule.ACTION,
            after={"grid.movement.apply_budget_overrides"},
        ),
        SystemSpec(
            "grid.movement_wraparound.continue_moves",
            continue_wraparound_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        ),
    )

    def build(self, app: App) -> None:
        super().build(app)
        configure_active_movement(app, "wraparound")
