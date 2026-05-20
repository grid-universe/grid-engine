from grid_engine.core.app import App
from grid_engine.examples.gameplay_worlds import build_basic_movement
from grid_engine.plugins.observation_image.plugin import ObservationImagePlugin
from grid_engine.plugins.observation_image.resources import RenderedImage


def test_observation_image_plugin_renders_into_resource() -> None:
    world = build_basic_movement()
    app = App()
    app.add_plugin(ObservationImagePlugin())

    app.finalize()
    app.reset(world)

    rendered = world.resources.get(RenderedImage)
    assert rendered.image is not None
    assert rendered.array is not None
    assert rendered.image.mode == "RGBA"
    assert rendered.array.shape == (457, 640, 4)
