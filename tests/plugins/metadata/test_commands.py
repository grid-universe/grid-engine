from grid_universe.core.world import World
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
    publish_entity_state_default,
    publish_world_state,
    remove_entity_state,
    remove_group,
    remove_tag,
    set_group,
)
from grid_universe.plugins.metadata.components import EntityPublishedState, Group, Tags
from grid_universe.plugins.metadata.resources import WorldPublishedState


def test_add_tag_merges_existing_tags() -> None:
    world = World()
    entity_id = world.create_entity()

    add_tag(world, entity_id, "locked")
    add_tag(world, entity_id, "required")

    assert world.get(entity_id, Tags) == Tags(frozenset({"locked", "required"}))


def test_add_tag_keeps_existing_tag_component() -> None:
    world = World()
    entity_id = world.create_entity()
    tags = Tags(frozenset({"locked"}))
    world.add_component(entity_id, tags)

    add_tag(world, entity_id, "locked")

    assert world.get(entity_id, Tags) is tags


def test_set_group_replaces_group_membership() -> None:
    world = World()
    entity_id = world.create_entity()

    set_group(world, entity_id, "key", "blue")
    set_group(world, entity_id, "portal", "1-2")

    assert world.get(entity_id, Group) == Group(name="portal", value="1-2")


def test_remove_tag_removes_only_requested_tag() -> None:
    world = World()
    entity_id = world.create_entity()
    world.add_component(entity_id, Tags(frozenset({"locked", "required"})))

    remove_tag(world, entity_id, "locked")

    assert world.get(entity_id, Tags) == Tags(frozenset({"required"}))


def test_remove_tag_removes_empty_tag_component() -> None:
    world = World()
    entity_id = world.create_entity()
    world.add_component(entity_id, Tags(frozenset({"locked"})))

    remove_tag(world, entity_id, "locked")

    assert world.get(entity_id, Tags) is None


def test_remove_group_removes_only_matching_group_name() -> None:
    world = World()
    entity_id = world.create_entity()
    set_group(world, entity_id, "key", "blue")

    remove_group(world, entity_id, "portal")
    assert world.get(entity_id, Group) == Group(name="key", value="blue")

    remove_group(world, entity_id, "key")
    assert world.get(entity_id, Group) is None


def test_publish_entity_state_merges_fields() -> None:
    world = World()
    entity_id = world.create_entity()

    publish_entity_state(world, entity_id, "agent", True)
    publish_entity_state(world, entity_id, "health_current", 2)

    assert world.get(entity_id, EntityPublishedState) == EntityPublishedState(
        {"agent": True, "health_current": 2}
    )


def test_publish_world_state_writes_resource_value() -> None:
    world = World()
    world.resources.add(WorldPublishedState())

    publish_world_state(world, "score", 7)

    assert world.resources.get(WorldPublishedState).values == {"score": 7}


def test_publish_entity_state_default_does_not_overwrite_existing_field() -> None:
    world = World()
    entity_id = world.create_entity()
    publish_entity_state(world, entity_id, "item_type", "core")

    publish_entity_state_default(world, entity_id, "item_type", "coin")

    state = world.get(entity_id, EntityPublishedState)
    assert state is not None
    assert dict(state.values)["item_type"] == "core"


def test_remove_entity_state_removes_only_requested_field() -> None:
    world = World()
    entity_id = world.create_entity()
    publish_entity_state(world, entity_id, "collectible", True)
    publish_entity_state(world, entity_id, "item_type", "coin")

    remove_entity_state(world, entity_id, "collectible")

    assert world.get(entity_id, EntityPublishedState) == EntityPublishedState(
        {"item_type": "coin"}
    )
