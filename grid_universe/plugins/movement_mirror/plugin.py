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
from grid_universe.plugins.movement_mirror.resources import MirrorMoveState
from grid_universe.plugins.movement_mirror.systems import (
    continue_mirror_moves_system,
    start_mirror_moves_system,
)
from grid_universe.plugins.position.plugin import PositionPlugin


class MirrorMovementPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MovementPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (MirrorMoveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.movement_mirror.start_moves",
            start_mirror_moves_system,
            Schedule.ACTION,
            after={"grid.movement.apply_budget_overrides"},
        ),
        SystemSpec(
            "grid.movement_mirror.continue_moves",
            continue_mirror_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        ),
    )

    def build(self, app: App) -> None:
        super().build(app)
        configure_active_movement(app, "mirror")
