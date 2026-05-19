from __future__ import annotations

from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum, auto

from grid_universe.core.world import World


class Schedule(StrEnum):
    INIT = auto()
    STEP_START = auto()
    ACTION = auto()
    RESOLVE = auto()
    STEP_END = auto()
    CLEANUP = auto()
    FINALIZE = auto()


SystemFn = Callable[[World], None]


class StopStep(Exception):
    """Signal that App.step should skip the rest of the current step."""


class ScheduleError(ValueError):
    pass


@dataclass(frozen=True)
class SystemSpec:
    id: str
    fn: SystemFn
    schedule: Schedule
    after: set[str] | frozenset[str] = field(default_factory=frozenset)
    before: set[str] | frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        object.__setattr__(self, "after", frozenset(self.after))
        object.__setattr__(self, "before", frozenset(self.before))


class Scheduler:
    def __init__(self) -> None:
        self._systems: dict[Schedule, dict[str, SystemSpec]] = defaultdict(dict)
        self._ordered: dict[Schedule, tuple[SystemSpec, ...]] = {}
        self._finalized = False

    def add_system(
        self,
        system_id: str,
        fn: SystemFn,
        schedule: Schedule,
        *,
        after: set[str] | frozenset[str] | None = None,
        before: set[str] | frozenset[str] | None = None,
    ) -> None:
        if self._finalized:
            raise ScheduleError("Cannot add systems after scheduler is finalized")
        systems = self._systems[schedule]
        if system_id in systems:
            raise ScheduleError(f"Duplicate system id: {system_id}")
        systems[system_id] = SystemSpec(
            id=system_id,
            fn=fn,
            schedule=schedule,
            after=after or frozenset(),
            before=before or frozenset(),
        )
        self._ordered.pop(schedule, None)

    def finalize(self) -> None:
        if self._finalized:
            return
        for schedule in Schedule:
            self._order(schedule)
        self._finalized = True

    def run(self, schedule: Schedule, world: World) -> None:
        for spec in self.systems(schedule):
            spec.fn(world)

    def systems(self, schedule: Schedule) -> tuple[SystemSpec, ...]:
        return self._order(schedule)

    def _order(self, schedule: Schedule) -> tuple[SystemSpec, ...]:
        cached = self._ordered.get(schedule)
        if cached is not None:
            return cached

        systems = self._systems.get(schedule, {})
        ids = set(systems)
        edges: dict[str, set[str]] = {system_id: set() for system_id in ids}
        indegree: dict[str, int] = {system_id: 0 for system_id in ids}

        for spec in systems.values():
            missing = (spec.after | spec.before) - ids
            if missing:
                raise ScheduleError(
                    f"System {spec.id} depends on missing systems: {sorted(missing)}"
                )
            for dep in spec.after:
                if spec.id not in edges[dep]:
                    edges[dep].add(spec.id)
                    indegree[spec.id] += 1
            for dependent in spec.before:
                if dependent not in edges[spec.id]:
                    edges[spec.id].add(dependent)
                    indegree[dependent] += 1

        ready = deque(
            sorted(system_id for system_id, degree in indegree.items() if degree == 0)
        )
        ordered_ids: list[str] = []
        while ready:
            current = ready.popleft()
            ordered_ids.append(current)
            for dependent in sorted(edges[current]):
                indegree[dependent] -= 1
                if indegree[dependent] == 0:
                    ready.append(dependent)

        if len(ordered_ids) != len(ids):
            raise ScheduleError(f"Cycle detected in {schedule} schedule")

        ordered = tuple(systems[system_id] for system_id in ordered_ids)
        self._ordered[schedule] = ordered
        return ordered
