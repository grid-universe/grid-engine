from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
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
class ObservationImagePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AppearancePlugin,
        MetadataPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(ImageObservationConfig)
        app.init_resource(ImageRenderCache)
        app.init_resource(RenderedImage)
        app.add_system(
            "grid.observation_image.render",
            render_image_system,
            Schedule.FINALIZE,
            after={
                "grid.appearance.update_direction_indicators",
                "grid.metadata.ready",
            },
        )
