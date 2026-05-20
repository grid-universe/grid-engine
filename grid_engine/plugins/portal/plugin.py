from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.blocking.plugin import BlockingPlugin
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.overlap.plugin import OverlapPlugin
from grid_engine.plugins.portal.systems import (
    publish_metadata_system,
    teleport_overlapping_entities_system,
)
from grid_engine.plugins.position.plugin import PositionPlugin


class PortalPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MetadataPlugin,
        OverlapPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.portal.teleport",
            teleport_overlapping_entities_system,
            Schedule.RESOLVE,
            after={"grid.overlap.detect"},
            before={"grid.position.apply_reactions", "grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.portal.publish_metadata",
            publish_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )
