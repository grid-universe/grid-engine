import pytest

from grid_universe.gridstate.entity import Entity
from grid_universe.plugins.agent.components import Agent


def test_grid_entity_id_is_optional_until_conversion() -> None:
    assert Entity().entity_id is None


def test_grid_entity_accepts_explicit_id() -> None:
    assert Entity(entity_id=7).entity_id == 7


def test_grid_entity_rejects_invalid_explicit_id() -> None:
    with pytest.raises(TypeError, match="entity_id"):
        Entity(entity_id="bad")  # type: ignore[arg-type]


def test_grid_entity_still_validates_components() -> None:
    with pytest.raises(TypeError, match="agent"):
        Entity(agent=object())  # type: ignore[arg-type]

    assert Entity(agent=Agent()).agent == Agent()
