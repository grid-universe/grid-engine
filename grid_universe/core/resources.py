from typing import Any, TypeVar, cast

T = TypeVar("T")


class ResourceError(LookupError):
    pass


class Resources:
    def __init__(self) -> None:
        self._values: dict[type[Any], Any] = {}

    def add(self, value: object) -> None:
        self._values[type(value)] = value

    def set(self, resource_type: type[T], value: T) -> None:
        self._values[resource_type] = value

    def get(self, resource_type: type[T]) -> T:
        value = self._values.get(resource_type)
        if value is None:
            raise ResourceError(f"Missing resource: {resource_type.__name__}")
        return cast(T, value)

    def has(self, resource_type: type[object]) -> bool:
        return resource_type in self._values

    def clear(self) -> None:
        self._values.clear()
