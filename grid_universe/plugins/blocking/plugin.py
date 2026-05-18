from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.blocking.systems import (
    block_move_intents_system,
    remove_occupancy_for_removed_entities_system,
    rebuild_occupancy_index_system,
    remove_blocking_system,
    sync_occupancy_index_system,
)
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.overlap.plugin import OverlapPlugin
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class BlockingPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MovementPlugin,
        LifecyclePlugin,
        OverlapPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(OccupancyIndex)
        app.add_system(
            "grid.blocking.occupancy_init",
            rebuild_occupancy_index_system,
            Schedule.INIT,
            after={"grid.position.init"},
        )
        app.add_system(
            "grid.blocking.occupancy_action",
            sync_occupancy_index_system,
            Schedule.ACTION,
            after={"grid.position.apply_action"},
        )
        app.add_system(
            "grid.blocking.occupancy_resolve",
            sync_occupancy_index_system,
            Schedule.RESOLVE,
            before={"grid.movement.apply_bypasses"},
        )
        app.add_system(
            "grid.blocking.occupancy_reactions",
            sync_occupancy_index_system,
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
        app.add_system(
            "grid.blocking.remove_entities",
            remove_occupancy_for_removed_entities_system,
            Schedule.CLEANUP,
            before={"grid.position.remove_entities"},
        )
