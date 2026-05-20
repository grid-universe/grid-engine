from dataclasses import dataclass

import pytest

from grid_universe.core.resources import ResourceError, Resources


@dataclass
class Counter:
    value: int


def test_resources_store_values_by_type() -> None:
    resources = Resources()
    counter = Counter(1)

    resources.add(counter)

    assert resources.has(Counter)
    assert resources.get(Counter) is counter


def test_resources_set_allows_explicit_resource_type() -> None:
    resources = Resources()

    resources.set(Counter, Counter(3))

    assert resources.get(Counter) == Counter(3)


def test_resources_get_or_add_uses_existing_resource() -> None:
    resources = Resources()
    counter = Counter(3)
    resources.add(counter)

    assert resources.get_or_add(Counter, lambda: Counter(4)) is counter


def test_resources_get_or_add_creates_missing_resource() -> None:
    resources = Resources()

    assert resources.get_or_add(Counter, lambda: Counter(4)) == Counter(4)


def test_resources_raise_for_missing_required_resource() -> None:
    resources = Resources()

    with pytest.raises(ResourceError, match="Counter"):
        resources.get(Counter)
