from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Protocol, TypeVar

if TYPE_CHECKING:
    from grid_universe.core.schedule import Schedule


class Intent(Protocol):
    schedule: ClassVar[Schedule]


T = TypeVar("T", bound=Intent)


class IntentBus:
    def __init__(self) -> None:
        self._intents: dict[type[Any], list[Any]] = {}
        self._pending_by_schedule: dict[Schedule, int] = {}

    def emit(self, intent: Intent) -> None:
        self._intents.setdefault(type(intent), []).append(intent)
        self._pending_by_schedule[intent.schedule] = (
            self._pending_by_schedule.get(intent.schedule, 0) + 1
        )

    def get(self, intent_type: type[T]) -> list[T]:
        return list(self._intents.get(intent_type, ()))

    def drain(self, intent_type: type[T]) -> list[T]:
        intents = self._intents.pop(intent_type, [])
        if intents:
            schedule = intent_type.schedule
            remaining = self._pending_by_schedule[schedule] - len(intents)
            if remaining:
                self._pending_by_schedule[schedule] = remaining
            else:
                del self._pending_by_schedule[schedule]
        return intents

    def clear(self) -> None:
        self._intents.clear()
        self._pending_by_schedule.clear()

    def has_pending(self, schedule: Schedule) -> bool:
        return self._pending_by_schedule.get(schedule, 0) > 0

    def has_any(self) -> bool:
        return bool(self._pending_by_schedule)
