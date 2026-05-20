from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numpy.typing import NDArray
from PIL.Image import Image as PILImage

from grid_universe.plugins.observation_image.renderer import (
    DEFAULT_ASSET_ROOT,
    DEFAULT_IMAGE_MAP,
    DEFAULT_RESOLUTION,
    DEFAULT_SUBICON_PERCENT,
    BaseCacheKey,
    ImageMap,
    TexCacheKey,
)


@dataclass
class ImageObservationConfig:
    enabled: bool = True
    resolution: int = DEFAULT_RESOLUTION
    subicon_percent: float = DEFAULT_SUBICON_PERCENT
    image_map: ImageMap = field(default_factory=lambda: DEFAULT_IMAGE_MAP)
    asset_root: str = DEFAULT_ASSET_ROOT


@dataclass
class ImageRenderCache:
    textures: dict[TexCacheKey, PILImage | None] = field(default_factory=dict)
    cells: dict[tuple[Any, ...], PILImage] = field(default_factory=dict)
    bases: dict[BaseCacheKey, PILImage] = field(default_factory=dict)


@dataclass
class RenderedImage:
    image: PILImage | None = None
    array: NDArray[np.uint8] | None = None
