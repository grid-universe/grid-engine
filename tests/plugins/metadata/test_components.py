from grid_universe.plugins.metadata.components import (
    EntityPublishedState,
    EntityRef,
    EntityRefs,
    Group,
    Tags,
)


def test_tags_defaults_to_empty_set() -> None:
    assert Tags().values == frozenset()


def test_group_names_a_grouping_category_and_value() -> None:
    assert Group(name="key", value="blue").name == "key"
    assert Group(name="key", value="blue").value == "blue"


def test_entity_published_state_defaults_to_empty_values() -> None:
    assert EntityPublishedState().values == ()


def test_entity_refs_name_explicit_references() -> None:
    assert EntityRef(1).id == 1
    assert EntityRefs((1, 2)).ids == (1, 2)
