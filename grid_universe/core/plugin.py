from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from grid_universe.core.app import App

from grid_universe.core.schedule import SystemSpec


ResourceType = type[object]


class Plugin:
    dependencies: ClassVar[tuple[type[Plugin], ...]] = ()

    def build(self, app: App) -> None:
        raise NotImplementedError


PluginType = type[Plugin]


class DeclarativePlugin(Plugin):
    resources: ClassVar[tuple[ResourceType, ...]] = ()
    systems: ClassVar[tuple[SystemSpec, ...]] = ()

    def build(self, app: App) -> None:
        for resource_type in self.resources:
            app.init_resource(resource_type)
        for system in self.systems:
            app.add_system(
                system.id,
                system.fn,
                system.schedule,
                after=system.after,
                before=system.before,
            )


class PluginError(ValueError):
    pass


def plugin_dependencies(plugin: Plugin) -> tuple[PluginType, ...]:
    return plugin.dependencies
