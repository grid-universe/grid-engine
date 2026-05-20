from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.blocking.plugin import BlockingPlugin
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.movement.plugin import MovementPlugin
from grid_engine.plugins.position.plugin import PositionPlugin
from grid_engine.plugins.push.systems import (
    collect_push_intents_system,
    publish_metadata_system,
)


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
