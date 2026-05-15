from dataclasses import dataclass, field

from grid_universe.core.world import World


@dataclass(frozen=True)
class Name:
    value: str


@dataclass
class Bag:
    values: set[int] = field(default_factory=set)


@dataclass(frozen=True)
class Missing:
    pass


def test_world_creates_and_reserves_entities() -> None:
    world = World()

    assert world.create_entity() == 1

    world.reserve_entity(10)

    assert world.entities == {1, 10}
    assert world.create_entity() == 11


def test_world_adds_sets_gets_and_removes_components() -> None:
    world = World()
    entity_id = 7

    world.add_component(entity_id, Name("first"))
    world.set_component(entity_id, Name, Name("second"))

    assert world.get(entity_id, Name) == Name("second")
    assert world.has(entity_id, Name)
    assert world.components(Name) == {entity_id: Name("second")}

    world.remove_component(entity_id, Name)

    assert world.get(entity_id, Name) is None

    world.remove_component(entity_id, Name)
    world.remove_component(entity_id, Missing)


def test_world_remove_entity_drops_all_components() -> None:
    world = World()
    entity_id = world.create_entity()
    world.add_component(entity_id, Name("agent"))
    world.add_component(entity_id, Bag({1}))

    world.remove_entity(entity_id)

    assert entity_id not in world.entities
    assert world.get(entity_id, Name) is None
    assert world.get(entity_id, Bag) is None


def test_world_clone_deep_copies_entities_components_and_resources() -> None:
    world = World()
    entity_id = world.create_entity()
    world.add_component(entity_id, Bag({1}))
    world.resources.add(Bag({2}))
    world.events.emit(Name("event"))
    world.intents.emit(Name("intent"))

    cloned = world.clone()
    cloned.components(Bag)[entity_id].values.add(3)
    cloned.resources.get(Bag).values.add(4)

    assert world.components(Bag)[entity_id].values == {1}
    assert world.resources.get(Bag).values == {2}
    assert cloned.entities == world.entities
    assert cloned.events.get(Name) == []
    assert cloned.intents.get(Name) == []


def test_world_reports_component_types() -> None:
    world = World()
    world.add_component(1, Name("agent"))
    world.add_component(2, Bag())

    assert set(world.component_types()) == {Name, Bag}
