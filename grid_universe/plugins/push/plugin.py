from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.push.systems import (
    collect_push_intents_system,
    publish_metadata_system,
)


@dataclass(frozen=True)
class PushPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MetadataPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.push.collect_intents",
            collect_push_intents_system,
            Schedule.RESOLVE,
            after={"grid.blocking.occupancy_resolve"},
            before={"grid.blocking.block_move_intents", "grid.movement.apply_blocks"},
        ),
        SystemSpec(
            "grid.push.publish_metadata",
            publish_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )
