from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.observation_info.resources import ObservationInfo
from grid_universe.plugins.observation_info.systems import build_observation_info_system


@dataclass(frozen=True)
class ObservationInfoPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin,)

    def build(self, app: App) -> None:
        app.init_resource(ObservationInfo)
        app.add_system(
            "grid.observation_info.build",
            build_observation_info_system,
            Schedule.FINALIZE,
            after={"grid.metadata.ready"},
        )
