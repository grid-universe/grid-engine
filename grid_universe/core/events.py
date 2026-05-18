from typing import Any, TypeVar

T = TypeVar("T")
ReaderID = str


class EventBus:
    def __init__(self) -> None:
        self._events: dict[type[Any], list[Any]] = {}
        self._readers: dict[tuple[ReaderID, type[Any]], int] = {}

    def emit(self, event: object) -> None:
        self._events.setdefault(type(event), []).append(event)

    def get(self, event_type: type[T]) -> list[T]:
        return list(self._events.get(event_type, ()))

    def read(self, event_type: type[T], reader_id: ReaderID) -> list[T]:
        events = self._events.get(event_type)
        if not events:
            return []
        key = (reader_id, event_type)
        start = min(self._readers.get(key, 0), len(events))
        self._readers[key] = len(events)
        if start == len(events):
            return []
        return events[start:]

    def clear(self) -> None:
        self._events.clear()
        self._readers.clear()
