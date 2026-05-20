from collections.abc import Callable
from typing import Any, TypeVar, cast

T = TypeVar("T")


class ResourceError(LookupError):
    pass


class Resources:
    def __init__(self) -> None:
        self._values: dict[type[Any], Any] = {}

    def add(self, value: object) -> None:
        self._values[type(value)] = value

    def add_many(self, *values: object) -> None:
        for value in values:
            self.add(value)

    def set(self, resource_type: type[T], value: T) -> None:
        self._values[resource_type] = value

    def get_or_add(
        self,
        resource_type: type[T],
        factory: Callable[[], T] | None = None,
    ) -> T:
        if resource_type not in self._values:
            self._values[resource_type] = (
                resource_type() if factory is None else factory()
            )
        return cast(T, self._values[resource_type])

    def get(self, resource_type: type[T]) -> T:
        value = self._values.get(resource_type)
        if value is None:
            raise ResourceError(f"Missing resource: {resource_type.__name__}")
        return cast(T, value)

    def has(self, resource_type: type[object]) -> bool:
        return resource_type in self._values
