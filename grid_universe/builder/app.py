from __future__ import annotations

from collections.abc import Callable, Iterable
from functools import lru_cache
from typing import Self, TypeVar

from grid_universe.builder.bundles import (
    MovementName,
    ObjectiveNames,
    ObservationName,
    MOVEMENT_PLUGINS,
    OBJECTIVE_PLUGINS,
    default_bundles,
)
from grid_universe.core.app import App
from grid_universe.core.plugin import PluginType
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.overlap.plugin import OverlapPlugin
from grid_universe.plugins.position.plugin import PositionPlugin

T = TypeVar("T")

_FUNDAMENTAL_PLUGINS: tuple[PluginType, ...] = (
    LifecyclePlugin,
    MetadataPlugin,
    PositionPlugin,
    AgentPlugin,
    MovementPlugin,
    OverlapPlugin,
    BlockingPlugin,
)


class AppBuilder:
    def __init__(self) -> None:
        self._plugins: list[PluginType] = list(_FUNDAMENTAL_PLUGINS)
        self._configurators: list[Callable[[App], None]] = []

    def use(self, *args: PluginType | tuple[PluginType, ...]) -> Self:
        for arg in args:
            if isinstance(arg, tuple):
                self._plugins.extend(arg)
            else:
                self._plugins.append(arg)
        return self

    def configure_resource(
        self,
        resource_type: type[T],
        configure: Callable[[T], None],
    ) -> Self:
        def configurator(app: App) -> None:
            app.configure_resource(resource_type, configure)

        self._configurators.append(configurator)
        return self

    def build(self) -> App:
        plugin_types = _dedupe_plugins(self._plugins)
        _validate_mechanics(plugin_types)
        app = App()
        for plugin_type in plugin_types:
            app.add_plugin(plugin_type())
        for configurator in self._configurators:
            configurator(app)
        app.finalize()
        return app


def _dedupe_plugins(plugin_types: Iterable[PluginType]) -> tuple[PluginType, ...]:
    seen: set[PluginType] = set()
    deduped: list[PluginType] = []
    for plugin_type in plugin_types:
        if plugin_type not in seen:
            seen.add(plugin_type)
            deduped.append(plugin_type)
    return tuple(deduped)


def _validate_mechanics(plugin_types: tuple[PluginType, ...]) -> None:
    plugins = set(plugin_types)

    movement_values = set(MOVEMENT_PLUGINS.values())
    movements = plugins & movement_values
    if len(movements) != 1:
        names = ", ".join(p.__name__ for p in movements) if movements else "none"
        raise ValueError(
            f"AppBuilder requires exactly one movement plugin; got {names}"
        )

    objective_values = set(OBJECTIVE_PLUGINS.values())
    if not plugins & objective_values:
        raise ValueError("AppBuilder requires at least one objective plugin")


@lru_cache(maxsize=None)
def default_app(
    movement: MovementName = "cardinal",
    objectives: ObjectiveNames = ("exit",),
    observation: ObservationName = "none",
) -> App:
    return (
        AppBuilder()
        .use(
            default_bundles(
                movement_name=movement,
                objective_names=objectives,
                observation_name=observation,
            )
        )
        .build()
    )
