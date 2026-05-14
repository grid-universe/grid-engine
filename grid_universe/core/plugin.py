from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from grid_universe.core.app import App


class Plugin:
    dependencies: ClassVar[tuple[type[Plugin], ...]] = ()

    def build(self, app: App) -> None:
        raise NotImplementedError


PluginType = type[Plugin]


class PluginError(ValueError):
    pass


def plugin_dependencies(plugin: Plugin) -> tuple[PluginType, ...]:
    return plugin.dependencies
