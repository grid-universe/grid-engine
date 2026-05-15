import numpy as np

from grid_universe.core.world import World
from grid_universe.plugins.observation_image.renderer import render
from grid_universe.plugins.observation_image.resources import (
    ImageObservationConfig,
    ImageRenderCache,
    RenderedImage,
)


def render_image_system(world: World) -> None:
    config = world.resources.get(ImageObservationConfig)
    if not config.enabled:
        return

    cache = world.resources.get(ImageRenderCache)
    rendered = world.resources.get(RenderedImage)

    image = render(
        world,
        resolution=config.resolution,
        subicon_percent=config.subicon_percent,
        image_map=config.image_map,
        asset_root=config.asset_root,
        cache=cache.textures,
        cell_cache=cache.cells,
        base_cache=cache.bases,
    )
    rendered.image = image
    rendered.array = np.array(image)
