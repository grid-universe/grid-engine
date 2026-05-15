from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_mirror.resources import MirrorMoveState
from grid_universe.plugins.movement_mirror.systems import (
    continue_mirror_moves_system,
    start_mirror_moves_system,
)


@dataclass(frozen=True)
class MirrorMovementPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MovementPlugin,)

    def build(self, app: App) -> None:
        app.init_resource(MirrorMoveState)
        app.add_system(
            "grid.movement_mirror.start_moves",
            start_mirror_moves_system,
            Schedule.ACTION,
            after={"grid.movement.apply_budget_overrides"},
        )
        app.add_system(
            "grid.movement_mirror.continue_moves",
            continue_mirror_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        )
