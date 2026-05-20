from grid_engine.core.app import App
from grid_engine.core.world import World
from grid_engine.plugins.appearance.plugin import AppearancePlugin
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.observation_image.plugin import ObservationImagePlugin
from grid_engine.plugins.observation_image.resources import (
    ImageObservationConfig,
    ImageRenderCache,
    RenderedImage,
)
from grid_engine.plugins.position.resources import GridConfig


def test_observation_image_plugin_registers_dependencies_and_resources() -> None:
    app = App()
    app.add_plugin(ObservationImagePlugin())
    app.configure_resource(
        ImageObservationConfig, lambda config: setattr(config, "enabled", False)
    )
    world = World()
    world.resources.add(GridConfig(1, 1))

    app.finalize()
    app.reset(world)

    assert app.has_plugin(AppearancePlugin)
    assert app.has_plugin(MetadataPlugin)
    assert world.resources.has(ImageObservationConfig)
    assert world.resources.has(ImageRenderCache)
    assert world.resources.has(RenderedImage)
