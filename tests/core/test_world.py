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
    world.events.emit("event")
    world.intents.emit(WorldIntent("intent"))

    world.clear_content()

    assert world.entities == set()
    assert world.components(str) == {}
    assert world.resources.get(str) == "resource"
    assert world.events.get(str) == ["event"]
    assert world.intents.get(WorldIntent) == [WorldIntent("intent")]
    assert world.create_entity() == 1


def test_world_clear_transient_state_preserves_content_and_resources() -> None:
    world = World()

    entity_id = world.create_entity()
    world.add_component(entity_id, "component")
    world.resources.add("resource")
    world.events.emit("event")
    world.intents.emit(WorldIntent("intent"))

    world.clear_transient_state()

    assert world.entities == {entity_id}
    assert world.components(str) == {entity_id: "component"}
    assert world.resources.get(str) == "resource"
    assert world.events.get(str) == []
    assert world.intents.get(WorldIntent) == []
