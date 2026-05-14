from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.overlap.plugin import OverlapPlugin
from grid_universe.plugins.portal.systems import teleport_overlapping_entities_system


@dataclass(frozen=True)
class PortalPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        OverlapPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.portal.teleport",
            teleport_overlapping_entities_system,
            Schedule.RESOLVE,
            after={"grid.overlap.detect"},
            before={"grid.position.apply_reactions", "grid.position.snapshot"},
        )
