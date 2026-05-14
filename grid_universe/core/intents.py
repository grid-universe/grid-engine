from dataclasses import dataclass
from typing import Any, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class StopStepIntent:
    pass


class IntentBus:
    def __init__(self) -> None:
        self._intents: dict[type[Any], list[Any]] = {}

    def emit(self, intent: object) -> None:
        self._intents.setdefault(type(intent), []).append(intent)

    def get(self, intent_type: type[T]) -> list[T]:
        return list(self._intents.get(intent_type, ()))

    def drain(self, intent_type: type[T]) -> list[T]:
        return list(self._intents.pop(intent_type, ()))

    def clear(self) -> None:
        self._intents.clear()

    def has_any(self) -> bool:
        return any(self._intents.values())
