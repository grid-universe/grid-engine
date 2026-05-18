from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from grid_universe.core.app import App

from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.core.world import World


ResourceType = type[object]
RepeatCondition = Callable[[World], bool]


class Plugin:
    dependencies: ClassVar[tuple[type[Plugin], ...]] = ()

    def build(self, app: App) -> None:
        raise NotImplementedError


PluginType = type[Plugin]


@dataclass(frozen=True, slots=True)
class ScheduleRepeat:
    schedule: Schedule
    condition_id: str
    condition: RepeatCondition


class DeclarativePlugin(Plugin):
    resources: ClassVar[tuple[ResourceType, ...]] = ()
    repeats: ClassVar[tuple[ScheduleRepeat, ...]] = ()
    systems: ClassVar[tuple[SystemSpec, ...]] = ()

    def build(self, app: App) -> None:
        for resource_type in self.resources:
            app.init_resource(resource_type)
        for repeat in self.repeats:
            app.repeat_schedule_while(
                repeat.schedule,
                repeat.condition_id,
                repeat.condition,
            )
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
