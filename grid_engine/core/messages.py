from typing import Any, TypeVar

T = TypeVar("T")
ReaderID = str


class MessageBus:
    def __init__(self) -> None:
        self._messages: dict[type[Any], list[Any]] = {}
        self._readers: dict[tuple[ReaderID, type[Any]], int] = {}

    def emit(self, message: object) -> None:
        self._messages.setdefault(type(message), []).append(message)

    def get(self, message_type: type[T]) -> list[T]:
        return list(self._messages.get(message_type, ()))

    def read(self, message_type: type[T], reader_id: ReaderID) -> list[T]:
        messages = self._messages.get(message_type)
        if not messages:
            return []
        key = (reader_id, message_type)
        start = min(self._readers.get(key, 0), len(messages))
        self._readers[key] = len(messages)
        if start == len(messages):
            return []
        return messages[start:]

    def clear(self) -> None:
        self._messages.clear()
        self._readers.clear()
