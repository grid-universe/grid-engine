from dataclasses import dataclass
from typing import ClassVar

import pytest

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType, plugin_dependencies
from grid_universe.core.schedule import Schedule
from grid_universe.core.world import World


@dataclass(frozen=True)
class ExamplePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = ()
    calls: list[str]

    def build(self, app: App) -> None:
        app.add_system(
            "plugin.system",
            lambda world: self.calls.append("ran"),
            Schedule.CLEANUP,
        )


def test_plugin_base_accepts_subclasses() -> None:
    calls: list[str] = []
    plugin: Plugin = ExamplePlugin(calls)
    app = App()
    world = World()

    app.add_plugin(plugin)
    app.finalize()
    app.reset(world)
    app.step(world)

    assert calls == ["ran"]


def test_plugin_dependencies_defaults_to_empty_tuple() -> None:
    assert plugin_dependencies(ExamplePlugin([])) == ()


def test_plugin_base_build_must_be_overridden() -> None:
    plugin = Plugin()

    with pytest.raises(NotImplementedError):
        plugin.build(App())
