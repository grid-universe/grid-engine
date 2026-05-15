from grid_universe.core.app import App
from grid_universe.examples.gameplay_levels import build_level_basic_movement
from grid_universe.plugins.observation_image.plugin import ObservationImagePlugin
from grid_universe.plugins.observation_image.resources import RenderedImage


def test_observation_image_plugin_renders_into_resource() -> None:
    world = build_level_basic_movement()
    app = App()
    app.add_plugin(ObservationImagePlugin())

    app.finalize()
    app.reset(world)

    rendered = world.resources.get(RenderedImage)
    assert rendered.image is not None
    assert rendered.array is not None
    assert rendered.image.mode == "RGBA"
    assert rendered.array.shape == (457, 640, 4)
