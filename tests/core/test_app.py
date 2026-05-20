from dataclasses import dataclass
from typing import ClassVar, cast

import pytest

from grid_universe.core.app import App, AppError
from grid_universe.core.plugin import Plugin, PluginError, PluginType
from grid_universe.core.schedule import Schedule, ScheduleError, StopStep
from grid_universe.core.world import World


@dataclass(frozen=True)
class RecordingPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = ()
    calls: list[str]

    def build(self, app: App) -> None:
        app.add_system(
            "record", lambda world: self.calls.append("ran"), Schedule.ACTION
        )


def test_app_add_plugin_builds_and_runs_registered_systems() -> None:
    app = App()
    calls: list[str] = []
    world = World()

    app.add_plugin(RecordingPlugin(calls))
    app.finalize()
    app.reset(world)
    app.step(world)

    assert calls == ["ran"]


def test_app_add_plugin_rejects_non_plugin_objects() -> None:
    with pytest.raises(PluginError, match="inherit from Plugin"):
        App().add_plugin(cast(Plugin, object()))


def test_app_add_plugin_registers_dependencies_first() -> None:
    calls: list[str] = []

    class DependencyPlugin(Plugin):
        dependencies: ClassVar[tuple[PluginType, ...]] = ()

        def build(self, app: App) -> None:
            calls.append("dependency")

    class DependentPlugin(Plugin):
        dependencies: ClassVar[tuple[PluginType, ...]] = (DependencyPlugin,)

        def build(self, app: App) -> None:
            calls.append("dependent")

    app = App()
    app.add_plugin(DependentPlugin())
    app.add_plugin(DependencyPlugin())

    assert calls == ["dependency", "dependent"]
    assert app.has_plugin(DependencyPlugin)
    assert app.has_plugin(DependentPlugin)
    assert app.plugins() == frozenset({DependencyPlugin, DependentPlugin})


def test_app_rejects_plugin_registration_after_finalize() -> None:
    app = App()
    calls: list[str] = []

    app.finalize()

    with pytest.raises(AppError, match="after app is finalized"):
        app.add_plugin(RecordingPlugin(calls))


def test_app_add_plugin_rejects_dependency_cycles() -> None:
    class FirstPlugin(Plugin):
        dependencies: ClassVar[tuple[PluginType, ...]] = ()

        def build(self, app: App) -> None:
            pass

    class SecondPlugin(Plugin):
        dependencies: ClassVar[tuple[PluginType, ...]] = (FirstPlugin,)

        def build(self, app: App) -> None:
            pass

    FirstPlugin.dependencies = (SecondPlugin,)

    with pytest.raises(PluginError, match="dependency cycle"):
        App().add_plugin(FirstPlugin())


def test_app_reset_ensures_and_configures_resources() -> None:
    @dataclass
    class CounterResource:
        value: int = 0

    class CounterPlugin(Plugin):
        dependencies: ClassVar[tuple[PluginType, ...]] = ()

        def build(self, app: App) -> None:
            app.init_resource(CounterResource)
            app.configure_resource(
                CounterResource,
                lambda resource: setattr(resource, "value", resource.value + 1),
            )

    app = App()
    world = World()

    app.add_plugin(CounterPlugin())
    app.finalize()
    app.reset(world)

    assert world.resources.get(CounterResource) == CounterResource(1)


def test_app_rejects_setup_mutations_after_finalize() -> None:
    app = App()

    @dataclass
    class CounterResource:
        value: int = 0

    app.finalize()

    with pytest.raises(AppError, match="after app is finalized"):
        app.init_resource(CounterResource)
    with pytest.raises(AppError, match="after app is finalized"):
        app.configure_resource(CounterResource, lambda resource: None)
    with pytest.raises(AppError, match="after app is finalized"):
        app.add_system("system", lambda world: None, Schedule.ACTION)


def test_app_step_runs_schedules_in_step_order() -> None:
    app = App()
    calls: list[str] = []
    world = World()

    app.add_system("start", lambda world: calls.append("start"), Schedule.STEP_START)
    app.add_system("action", lambda world: calls.append("action"), Schedule.ACTION)
    app.add_system("resolve", lambda world: calls.append("resolve"), Schedule.RESOLVE)
    app.add_system("end", lambda world: calls.append("end"), Schedule.STEP_END)
    app.add_system("cleanup", lambda world: calls.append("cleanup"), Schedule.CLEANUP)
    app.add_system(
        "finalize", lambda world: calls.append("finalize"), Schedule.FINALIZE
    )

    app.finalize()
    app.reset(world)
    calls.clear()
    app.step(world)

    assert calls == [
        "start",
        "action",
        "resolve",
        "end",
        "cleanup",
        "finalize",
    ]


def test_app_reset_runs_init_and_finalize_schedules() -> None:
    app = App()
    calls: list[str] = []

    app.add_system("init", lambda world: calls.append("init"), Schedule.INIT)
    app.add_system(
        "finalize", lambda world: calls.append("finalize"), Schedule.FINALIZE
    )

    app.finalize()
    app.reset(World())

    assert calls == ["init", "finalize"]


def test_app_applies_commands_between_systems() -> None:
    @dataclass(frozen=True)
    class Marker:
        pass

    app = App()
    world = World()
    seen: list[bool] = []
    entity_id = world.create_entity()

    def queue_marker(world: World) -> None:
        world.commands.add_component(entity_id, Marker())

    def read_marker(world: World) -> None:
        seen.append(world.has(entity_id, Marker))

    app.add_system("queue_marker", queue_marker, Schedule.ACTION)
    app.add_system(
        "read_marker",
        read_marker,
        Schedule.ACTION,
        after={"queue_marker"},
    )

    app.finalize()
    app.reset(world)
    app.step(world)

    assert seen == [True]


def test_app_clears_pending_commands_when_system_stops() -> None:
    @dataclass(frozen=True)
    class Marker:
        pass

    app = App()
    world = World()
    entity_id = world.create_entity()

    def stop_after_queue(world: World) -> None:
        world.commands.add_component(entity_id, Marker())
        raise StopStep()

    app.add_system("stop_after_queue", stop_after_queue, Schedule.ACTION)

    app.finalize()
    app.reset(world)
    app.step(world)

    assert not world.has(entity_id, Marker)


def test_app_reset_preserves_existing_resources_and_configures_once() -> None:
    @dataclass
    class CounterResource:
        value: int = 0

    app = App()
    world = World()
    world.resources.add(CounterResource(100))

    app.init_resource(CounterResource)
    app.configure_resource(
        CounterResource,
        lambda resource: setattr(resource, "value", resource.value + 1),
    )

    app.finalize()
    app.reset(world)

    assert world.resources.get(CounterResource) == CounterResource(101)


def test_app_reset_uses_existing_source_resources_during_init() -> None:
    @dataclass
    class SourceResource:
        value: int | None = None

    app = App()
    world = World()
    seen: list[int | None] = []

    app.init_resource(SourceResource)
    world.resources.add(SourceResource(7))
    app.add_system(
        "init",
        lambda world: seen.append(world.resources.get(SourceResource).value),
        Schedule.INIT,
    )

    app.finalize()
    app.reset(world)

    assert seen == [7]
    assert world.resources.get(SourceResource) == SourceResource(7)


def test_app_step_requires_reset() -> None:
    app = App()
    app.finalize()

    with pytest.raises(AppError, match="reset before stepping"):
        app.step(World())


def test_app_reset_requires_finalize() -> None:
    app = App()

    with pytest.raises(AppError, match="before app is finalized"):
        app.reset(World())


def test_app_step_requires_finalize() -> None:
    app = App()

    with pytest.raises(AppError, match="before app is finalized"):
        app.step(World())


def test_app_step_repeats_schedules_while_their_intents_are_pending() -> None:
    app = App()
    calls: list[str] = []
    world = World()

    @dataclass(frozen=True)
    class PendingResolve:
        schedule: ClassVar[Schedule] = Schedule.RESOLVE

        pass

    def action(world: World) -> None:
        calls.append("action")
        world.intents.emit(PendingResolve())

    def resolve(world: World) -> None:
        calls.append("resolve")
        if calls.count("resolve") == 1:
            return
        world.intents.drain(PendingResolve)

    app.add_system("action", action, Schedule.ACTION)
    app.add_system("resolve", resolve, Schedule.RESOLVE)

    app.finalize()
    app.reset(world)
    app.step(world)

    assert calls == ["action", "resolve", "resolve"]


def test_app_finalize_validates_system_ordering() -> None:
    app = App()
    app.add_system("lonely", lambda world: None, Schedule.ACTION, after={"missing"})

    with pytest.raises(ScheduleError, match="missing"):
        app.finalize()


def test_app_step_stops_when_system_raises_stop_step() -> None:
    app = App()
    calls: list[str] = []
    world = World()

    @dataclass(frozen=True)
    class LeftoverIntent:
        schedule: ClassVar[Schedule] = Schedule.ACTION

    def guard(world: World) -> None:
        calls.append("guard")
        world.intents.emit(LeftoverIntent())
        raise StopStep()

    app.add_system("guard", guard, Schedule.STEP_START)
    app.add_system("action", lambda world: calls.append("action"), Schedule.ACTION)

    app.finalize()
    app.reset(world)
    app.step(world)

    assert calls == ["guard"]
    assert world.intents.get(LeftoverIntent) == []


def test_app_step_can_stop_from_action_resolve_and_step_end() -> None:
    def app_with_stop(schedule: Schedule) -> tuple[App, list[str]]:
        app = App()
        calls: list[str] = []

        for current in Schedule:

            def system(world: World, current: Schedule = current) -> None:
                calls.append(current.value)
                if current == schedule:
                    raise StopStep()

            app.add_system(current.value, system, current)
        return app, calls

    app, calls = app_with_stop(Schedule.ACTION)
    world = World()
    app.finalize()
    app.reset(world)
    calls.clear()
    app.step(world)
    assert calls == ["step_start", "action", "finalize"]

    app, calls = app_with_stop(Schedule.RESOLVE)
    world = World()
    app.finalize()
    app.reset(world)
    calls.clear()
    app.step(world)
    assert calls == ["step_start", "action", "resolve", "finalize"]

    app, calls = app_with_stop(Schedule.STEP_END)
    world = World()
    app.finalize()
    app.reset(world)
    calls.clear()
    app.step(world)
    assert calls == ["step_start", "action", "resolve", "step_end", "finalize"]


def test_app_pending_intent_schedule_stops_when_system_stops() -> None:
    app = App()
    calls: list[str] = []

    @dataclass(frozen=True)
    class PendingResolve:
        schedule: ClassVar[Schedule] = Schedule.RESOLVE

        pass

    def action(world: World) -> None:
        calls.append("action")
        world.intents.emit(PendingResolve())

    def resolve(world: World) -> None:
        calls.append("resolve")
        raise StopStep()

    app.add_system("action", action, Schedule.ACTION)
    app.add_system("resolve", resolve, Schedule.RESOLVE)
    app.add_system("cleanup", lambda world: calls.append("cleanup"), Schedule.CLEANUP)

    world = World()
    app.finalize()
    app.reset(world)
    app.step(world)

    assert calls == ["action", "resolve"]
