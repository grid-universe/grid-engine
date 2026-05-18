from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.appearance.plugin import AppearancePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.observation_image.resources import (
    ImageObservationConfig,
    ImageRenderCache,
    RenderedImage,
)
from grid_universe.plugins.observation_image.systems import render_image_system
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class ObservationImagePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AppearancePlugin,
        MetadataPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (
        ImageObservationConfig,
        ImageRenderCache,
        RenderedImage,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.observation_image.render",
            render_image_system,
            Schedule.FINALIZE,
            after={
                "grid.appearance.update_direction_indicators",
                "grid.metadata.ready",
            },
        ),
    )
