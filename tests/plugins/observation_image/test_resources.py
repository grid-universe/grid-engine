from grid_universe.plugins.observation_image.renderer import DEFAULT_IMAGE_MAP
from grid_universe.plugins.observation_image.resources import (
    ImageObservationConfig,
    ImageRenderCache,
    RenderedImage,
)


def test_image_observation_config_uses_default_renderer_settings() -> None:
    config = ImageObservationConfig()

    assert config.enabled
    assert config.resolution == 640
    assert config.image_map is DEFAULT_IMAGE_MAP
    assert config.asset_root.endswith("grid_universe/assets")


def test_render_cache_and_rendered_image_start_empty() -> None:
    cache = ImageRenderCache()
    rendered = RenderedImage()

    assert cache.textures == {}
    assert cache.cells == {}
    assert cache.bases == {}
    assert rendered.image is None
    assert rendered.array is None
