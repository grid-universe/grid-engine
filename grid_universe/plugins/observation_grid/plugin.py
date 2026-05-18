from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.appearance.plugin import AppearancePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.observation_grid.systems import (
    build_grid_observation_system,
)
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class ObservationGridPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AppearancePlugin,
        MetadataPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(GridObservation)
        app.add_system(
            "grid.observation_grid.build",
            build_grid_observation_system,
            Schedule.FINALIZE,
            after={"grid.metadata.ready"},
        )
