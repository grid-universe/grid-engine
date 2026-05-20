from typing import ClassVar

from grid_engine.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.observation_info.resources import ObservationInfo
from grid_engine.plugins.observation_info.systems import build_observation_info_system


class ObservationInfoPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin,)

    resources: ClassVar[tuple[ResourceType, ...]] = (ObservationInfo,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.observation_info.build",
            build_observation_info_system,
            Schedule.FINALIZE,
            after={"grid.metadata.ready"},
        ),
    )
