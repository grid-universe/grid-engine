from typing import ClassVar

from grid_engine.core.app import App
from grid_engine.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.movement.api import configure_active_movement
from grid_engine.plugins.agent.plugin import AgentPlugin
from grid_engine.plugins.blocking.plugin import BlockingPlugin
from grid_engine.plugins.movement.plugin import MovementPlugin
from grid_engine.plugins.movement_slippery.resources import SlipperyMoveState
from grid_engine.plugins.movement_slippery.systems import (
    continue_slippery_moves_system,
    start_slippery_moves_system,
)
from grid_engine.plugins.position.plugin import PositionPlugin


class SlipperyMovementPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        BlockingPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (SlipperyMoveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.movement_slippery.start_moves",
            start_slippery_moves_system,
            Schedule.ACTION,
            after={
                "grid.blocking.occupancy_action",
                "grid.movement.apply_budget_overrides",
            },
        ),
        SystemSpec(
            "grid.movement_slippery.continue_moves",
            continue_slippery_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        ),
    )

    def build(self, app: App) -> None:
        super().build(app)
        configure_active_movement(app, "slippery")
