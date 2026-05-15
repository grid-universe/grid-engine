from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.blocking.systems import (
    block_move_intents_system,
    rebuild_occupancy_index_system,
    remove_blocking_system,
)
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.overlap.plugin import OverlapPlugin
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class BlockingPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MovementPlugin,
        OverlapPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(OccupancyIndex)
        app.add_system(
            "grid.blocking.occupancy_begin",
            rebuild_occupancy_index_system,
            Schedule.STEP_START,
            after={"grid.position.prepare"},
        )
        app.add_system(
            "grid.blocking.occupancy_action",
            rebuild_occupancy_index_system,
            Schedule.ACTION,
            after={"grid.position.apply_action"},
        )
        app.add_system(
            "grid.blocking.occupancy_resolve",
            rebuild_occupancy_index_system,
            Schedule.RESOLVE,
            before={"grid.movement.apply_bypasses"},
        )
        app.add_system(
            "grid.blocking.occupancy_reactions",
            rebuild_occupancy_index_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_resolve"},
            before={"grid.overlap.detect"},
        )
        app.add_system(
            "grid.blocking.block_move_intents",
            block_move_intents_system,
            Schedule.RESOLVE,
            after={
                "grid.blocking.occupancy_resolve",
                "grid.movement.apply_bypasses",
            },
            before={"grid.movement.apply_blocks"},
        )
        app.add_system(
            "grid.blocking.remove",
            remove_blocking_system,
            Schedule.CLEANUP,
        )
