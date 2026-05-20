from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.schedule import Schedule
from grid_universe.core.world import World


@dataclass(frozen=True)
class WorldIntent:
    schedule: ClassVar[Schedule] = Schedule.ACTION

    value: str


def test_world_clear_content_preserves_resources() -> None:
    world = World()

    entity_id = world.create_entity()
    world.add_component(entity_id, "component")
    world.resources.add("resource")
    world.messages.emit("message")
    world.intents.emit(WorldIntent("intent"))
    world.commands.spawn("queued")

    world.clear_content()

    assert world.entities == set()
    assert world.components(str) == {}
    world.commands.apply()
    assert world.resources.get(str) == "resource"
    assert world.messages.get(str) == ["message"]
    assert world.intents.get(WorldIntent) == [WorldIntent("intent")]
    assert world.create_entity() == 1


def test_world_clear_transient_state_preserves_content_and_resources() -> None:
    world = World()

    entity_id = world.create_entity()
    world.add_component(entity_id, "component")
    world.resources.add("resource")
    world.messages.emit("message")
    world.intents.emit(WorldIntent("intent"))
    world.commands.add_component(entity_id, "queued")

    world.clear_transient_state()

    assert world.entities == {entity_id}
    assert world.components(str) == {entity_id: "component"}
    world.commands.apply()
    assert world.resources.get(str) == "resource"
    assert world.messages.get(str) == []
    assert world.intents.get(WorldIntent) == []


def test_world_spawn_adds_entity_and_components() -> None:
    world = World()

    entity_id = world.spawn("component", 3)

    assert entity_id == 1
    assert world.entities == {1}
    assert world.get(entity_id, str) == "component"
    assert world.get(entity_id, int) == 3


def test_world_spawn_rejects_duplicate_explicit_entity_id() -> None:
    world = World()

    world.spawn(entity_id=5)

    try:
        world.spawn(entity_id=5)
    except ValueError as error:
        assert str(error) == "EntityID 5 already exists"
    else:
        raise AssertionError("duplicate explicit entity id was accepted")
