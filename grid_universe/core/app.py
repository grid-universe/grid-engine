from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

from grid_universe.core.intents import StopStepIntent
from grid_universe.core.plugin import (
    Plugin,
    PluginError,
    PluginType,
    plugin_dependencies,
)
from grid_universe.core.schedule import (
    Schedule,
    ScheduleError,
    Scheduler,
    SystemFn,
    SystemSpec,
)
from grid_universe.core.world import World

T = TypeVar("T")
ResourceFactory = Callable[[], object]
ResourceConfigurator = Callable[[World], None]
RepeatCondition = Callable[[World], bool]


@dataclass(frozen=True)
class _InitializedWorld:
    app_id: int


class AppError(ValueError):
    pass


class App:
    def __init__(self) -> None:
        self.scheduler = Scheduler()
        self._plugins: set[PluginType] = set()
        self._building_plugins: list[PluginType] = []
        self._resource_factories: dict[type[object], ResourceFactory] = {}
        self._resource_configurators: list[ResourceConfigurator] = []
        self._repeat_conditions: dict[Schedule, dict[str, RepeatCondition]] = {}
        self._systems_by_schedule: dict[Schedule, tuple[SystemSpec, ...]] = {}
        self._finalized = False

    def add_plugin(self, plugin: Plugin) -> None:
        self._ensure_not_finalized("add plugins")
        if not isinstance(plugin, Plugin):
            raise PluginError("Plugins must inherit from Plugin")

        plugin_type = type(plugin)
        if plugin_type in self._plugins:
            return
        if plugin_type in self._building_plugins:
            cycle = [p.__name__ for p in self._building_plugins]
            cycle.append(plugin_type.__name__)
            raise PluginError(f"Plugin dependency cycle: {' -> '.join(cycle)}")

        self._building_plugins.append(plugin_type)
        try:
            for dependency_type in plugin_dependencies(plugin):
                self.add_plugin(dependency_type())
            plugin.build(self)
            self._plugins.add(plugin_type)
        finally:
            self._building_plugins.pop()

    def has_plugin(self, plugin_type: PluginType) -> bool:
        return plugin_type in self._plugins

    def plugins(self) -> frozenset[PluginType]:
        return frozenset(self._plugins)

    def init_resource(
        self,
        resource_type: type[T],
        factory: Callable[[], T] | None = None,
    ) -> None:
        self._ensure_not_finalized("initialize resources")
        self._resource_factories[resource_type] = factory or resource_type

    def configure_resource(
        self,
        resource_type: type[T],
        configure: Callable[[T], None],
    ) -> None:
        self._ensure_not_finalized("configure resources")

        def configure_world(world: World) -> None:
            configure(world.resources.get(resource_type))

        self._resource_configurators.append(configure_world)

    def add_system(
        self,
        system_id: str,
        fn: SystemFn,
        schedule: Schedule,
        *,
        after: set[str] | frozenset[str] | None = None,
        before: set[str] | frozenset[str] | None = None,
    ) -> None:
        self._ensure_not_finalized("add systems")
        self.scheduler.add_system(
            system_id,
            fn,
            schedule,
            after=after,
            before=before,
        )

    def repeat_schedule_while(
        self,
        schedule: Schedule,
        condition_id: str,
        condition: RepeatCondition,
    ) -> None:
        self._ensure_not_finalized("add repeat conditions")
        conditions = self._repeat_conditions.setdefault(schedule, {})
        if condition_id in conditions:
            raise ScheduleError(f"Duplicate repeat condition id: {condition_id}")
        conditions[condition_id] = condition

    def finalize(self) -> None:
        if self._finalized:
            return
        self.scheduler.finalize()
        self._systems_by_schedule = {
            schedule: self.scheduler.systems(schedule) for schedule in Schedule
        }
        self._finalized = True

    def reset(self, world: World) -> None:
        self._ensure_finalized("reset world")
        world.clear_transient_state()
        self._ensure_resources(world)
        self._run_step_schedule(Schedule.INIT, world)
        self._configure_resources(world)
        world.resources.set(_InitializedWorld, _InitializedWorld(id(self)))
        self._run_step_schedule(Schedule.FINALIZE, world)

    def step(self, world: World) -> None:
        self._ensure_finalized("step world")
        self._ensure_initialized(world)
        world.clear_transient_state()

        should_continue = self._run_step_schedule(Schedule.STEP_START, world)
        if should_continue:
            should_continue = self._run_step_schedule(Schedule.ACTION, world)
        if should_continue:
            should_continue = self._run_repeating_schedule(Schedule.RESOLVE, world)
        if should_continue:
            should_continue = self._run_step_schedule(Schedule.STEP_END, world)
        if should_continue:
            self._run_step_schedule(Schedule.CLEANUP, world)
        self._run_step_schedule(Schedule.FINALIZE, world)

    def _run_step_schedule(self, schedule: Schedule, world: World) -> bool:
        for spec in self._systems_by_schedule[schedule]:
            spec.fn(world)
            if world.intents.drain(StopStepIntent):
                world.intents.clear()
                return False
        return True

    def _run_repeating_schedule(self, schedule: Schedule, world: World) -> bool:
        while True:
            if not self._run_step_schedule(schedule, world):
                return False
            if not self._should_repeat(schedule, world):
                return True

    def _should_repeat(self, schedule: Schedule, world: World) -> bool:
        return any(
            condition(world)
            for condition in self._repeat_conditions.get(schedule, {}).values()
        )

    def _ensure_resources(self, world: World) -> None:
        for resource_type, factory in self._resource_factories.items():
            if not world.resources.has(resource_type):
                world.resources.set(resource_type, factory())

    def _configure_resources(self, world: World) -> None:
        for configure in self._resource_configurators:
            configure(world)

    def _ensure_initialized(self, world: World) -> None:
        if not world.resources.has(_InitializedWorld):
            raise AppError("World must be reset before stepping")
        initialized = world.resources.get(_InitializedWorld)
        if initialized.app_id != id(self):
            raise AppError("World was reset by a different app")

    def _ensure_not_finalized(self, operation: str) -> None:
        if self._finalized:
            raise AppError(f"Cannot {operation} after app is finalized")

    def _ensure_finalized(self, operation: str) -> None:
        if not self._finalized:
            raise AppError(f"Cannot {operation} before app is finalized")
