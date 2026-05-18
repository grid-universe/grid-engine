from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.lifecycle.systems import remove_entities_system
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.position.systems import (
    remove_positions_for_removed_entities_system,
)


@dataclass(frozen=True)
class LifecyclePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (PositionPlugin,)

    def build(self, app: App) -> None:
        app.add_system(
            "grid.position.remove_entities",
            remove_positions_for_removed_entities_system,
            Schedule.CLEANUP,
            before={"grid.lifecycle.remove"},
        )
        app.add_system(
            "grid.lifecycle.remove",
            remove_entities_system,
            Schedule.CLEANUP,
        )
