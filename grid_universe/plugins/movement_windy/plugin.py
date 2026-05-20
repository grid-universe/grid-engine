from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.movement.api import configure_active_movement
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.clock.plugin import ClockPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_windy.resources import WindyMoveState
from grid_universe.plugins.movement_windy.systems import (
    continue_windy_moves_system,
    start_windy_moves_system,
)
from grid_universe.plugins.position.plugin import PositionPlugin


class WindyMovementPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        ClockPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (WindyMoveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.movement_windy.start_moves",
            start_windy_moves_system,
            Schedule.ACTION,
            after={"grid.movement.apply_budget_overrides"},
        ),
        SystemSpec(
            "grid.movement_windy.continue_moves",
            continue_windy_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        ),
    )

    def build(self, app: App) -> None:
        super().build(app)
        configure_active_movement(app, "windy")
