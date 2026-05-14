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


def test_resources_raise_for_missing_required_resource() -> None:
    resources = Resources()

    with pytest.raises(ResourceError, match="Counter"):
        resources.get(Counter)


def test_resources_clear_removes_all_values() -> None:
    resources = Resources()
    resources.add(Counter(1))

    resources.clear()

    assert not resources.has(Counter)
