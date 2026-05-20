from typing import ClassVar

from grid_engine.core.app import App
from grid_engine.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.agent.plugin import AgentPlugin
from grid_engine.plugins.blocking.plugin import BlockingPlugin
from grid_engine.plugins.movement.api import configure_active_movement
from grid_engine.plugins.movement.plugin import MovementPlugin
from grid_engine.plugins.movement_gravity.resources import GravityMoveState
from grid_engine.plugins.movement_gravity.systems import (
    continue_gravity_moves_system,
    start_gravity_moves_system,
)
from grid_engine.plugins.position.plugin import PositionPlugin


class GravityMovementPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        BlockingPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (GravityMoveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.movement_gravity.start_moves",
            start_gravity_moves_system,
            Schedule.ACTION,
            after={
                "grid.blocking.occupancy_action",
                "grid.movement.apply_budget_overrides",
            },
        ),
        SystemSpec(
            "grid.movement_gravity.continue_moves",
            continue_gravity_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        ),
    )

    def build(self, app: App) -> None:
        super().build(app)
        configure_active_movement(app, "gravity")
