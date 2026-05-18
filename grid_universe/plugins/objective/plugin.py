from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.plugins.metadata.plugin import MetadataPlugin


@dataclass(frozen=True)
class ObjectivePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin,)
