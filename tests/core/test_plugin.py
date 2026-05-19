from dataclasses import dataclass
from typing import ClassVar

import pytest

from grid_universe.core.app import App
from grid_universe.core.plugin import (
    DeclarativePlugin,
    Plugin,
    PluginType,
    ResourceType,
    plugin_dependencies,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.core.world import World


@dataclass
class CounterResource:
    value: int = 0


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


def test_declarative_plugin_registers_resources_and_systems() -> None:
    def increment_counter(world: World) -> None:
        world.resources.get(CounterResource).value += 1

    @dataclass(frozen=True)
    class ExampleDeclarativePlugin(DeclarativePlugin):
        resources: ClassVar[tuple[ResourceType, ...]] = (CounterResource,)
        systems: ClassVar[tuple[SystemSpec, ...]] = (
            SystemSpec(
                "test.counter.increment",
                increment_counter,
                Schedule.RESOLVE,
            ),
        )

    app = App()
    world = World()

    app.add_plugin(ExampleDeclarativePlugin())
    app.finalize()
    app.reset(world)
    app.step(world)

    assert world.resources.get(CounterResource).value == 1


def test_declarative_plugin_preserves_system_ordering_edges() -> None:
    calls: list[str] = []

    def first(world: World) -> None:
        calls.append("first")

    def second(world: World) -> None:
        calls.append("second")

    @dataclass(frozen=True)
    class OrderedDeclarativePlugin(DeclarativePlugin):
        systems: ClassVar[tuple[SystemSpec, ...]] = (
            SystemSpec(
                "test.order.second",
                second,
                Schedule.CLEANUP,
                after={"test.order.first"},
            ),
            SystemSpec(
                "test.order.first",
                first,
                Schedule.CLEANUP,
            ),
        )

    app = App()
    world = World()

    app.add_plugin(OrderedDeclarativePlugin())
    app.finalize()
    app.reset(world)
    app.step(world)

    assert calls == ["first", "second"]


def test_plugin_dependencies_defaults_to_empty_tuple() -> None:
    assert plugin_dependencies(ExamplePlugin([])) == ()


def test_plugin_base_build_must_be_overridden() -> None:
    plugin = Plugin()

    with pytest.raises(NotImplementedError):
        plugin.build(App())
