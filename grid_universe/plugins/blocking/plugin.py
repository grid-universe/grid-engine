from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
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


class BlockingPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MovementPlugin,
        LifecyclePlugin,
        OverlapPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (OccupancyIndex,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.blocking.occupancy_init",
            rebuild_occupancy_index_system,
            Schedule.INIT,
            after={"grid.position.init"},
        ),
        SystemSpec(
            "grid.blocking.occupancy_action",
            sync_occupancy_index_system,
            Schedule.ACTION,
            after={"grid.position.apply_action"},
        ),
        SystemSpec(
            "grid.blocking.occupancy_resolve",
            sync_occupancy_index_system,
            Schedule.RESOLVE,
            before={"grid.movement.apply_bypasses"},
        ),
        SystemSpec(
            "grid.blocking.occupancy_reactions",
            sync_occupancy_index_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_resolve"},
            before={"grid.overlap.detect"},
        ),
        SystemSpec(
            "grid.blocking.occupancy_after_reactions",
            sync_occupancy_index_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_reactions"},
            before={"grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.blocking.block_move_intents",
            block_move_intents_system,
            Schedule.RESOLVE,
            after={"grid.blocking.occupancy_resolve", "grid.movement.apply_bypasses"},
            before={"grid.movement.apply_blocks"},
        ),
        SystemSpec("grid.blocking.remove", remove_blocking_system, Schedule.CLEANUP),
        SystemSpec(
            "grid.blocking.remove_entities",
            remove_occupancy_for_removed_entities_system,
            Schedule.CLEANUP,
            before={"grid.position.remove_entities"},
        ),
    )
