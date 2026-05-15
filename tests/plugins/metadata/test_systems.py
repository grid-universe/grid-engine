from grid_universe.core.world import World
from grid_universe.plugins.metadata.components import EntityPublishedState, Group, Tags
from grid_universe.plugins.metadata.resources import WorldPublishedState
from grid_universe.plugins.metadata.systems import (
    metadata_ready_system,
    prepare_published_state_system,
)


def test_metadata_ready_system_is_only_an_ordering_barrier() -> None:
    world = World()
    entity_id = world.create_entity()
    world.add_component(entity_id, Tags(frozenset({"locked"})))
    world.add_component(entity_id, Group(name="key", value="blue"))

    metadata_ready_system(world)

    assert world.get(entity_id, Tags) == Tags(frozenset({"locked"}))
    assert world.get(entity_id, Group) == Group(name="key", value="blue")


def test_prepare_published_state_clears_only_published_state() -> None:
    world = World()
    entity_id = world.create_entity()
    world.resources.add(WorldPublishedState({"score": 5}))
    world.add_component(entity_id, EntityPublishedState((("agent", True),)))
    world.add_component(entity_id, Tags(frozenset({"locked"})))

    prepare_published_state_system(world)

    assert world.resources.get(WorldPublishedState).values == {}
    assert world.get(entity_id, EntityPublishedState) is None
    assert world.get(entity_id, Tags) == Tags(frozenset({"locked"}))
