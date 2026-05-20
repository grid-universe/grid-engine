from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from grid_universe.core.entity import EntityID

if TYPE_CHECKING:
    from grid_universe.core.world import World


class Command(Protocol):
    def apply(self, world: World) -> None: ...


@dataclass(frozen=True)
class SpawnEntityCommand:
    entity_id: EntityID
    components: tuple[object, ...]

    def apply(self, world: World) -> None:
        world.reserve_entity(self.entity_id)
        for component in self.components:
            world.add_component(self.entity_id, component)


@dataclass(frozen=True)
class DespawnEntityCommand:
    entity_id: EntityID

    def apply(self, world: World) -> None:
        world._remove_entity(self.entity_id)


@dataclass(frozen=True)
class AddComponentCommand:
    entity_id: EntityID
    component: object

    def apply(self, world: World) -> None:
        world.add_component(self.entity_id, self.component)


@dataclass(frozen=True)
class RemoveComponentCommand:
    entity_id: EntityID
    component_type: type[object]

    def apply(self, world: World) -> None:
        world.remove_component(self.entity_id, self.component_type)


class Commands:
    def __init__(self, world: World) -> None:
        self._world = world
        self._queue: deque[Command] = deque()

    def queue(self, command: Command) -> None:
        self._queue.append(command)

    def spawn(self, *components: object) -> EntityID:
        entity_id = self._world.allocator.create()
        self.queue(SpawnEntityCommand(entity_id, components))
        return entity_id

    def despawn(self, entity_id: EntityID) -> None:
        self.queue(DespawnEntityCommand(entity_id))

    def add_component(self, entity_id: EntityID, component: object) -> None:
        self.queue(AddComponentCommand(entity_id, component))

    def remove_component(
        self, entity_id: EntityID, component_type: type[object]
    ) -> None:
        self.queue(RemoveComponentCommand(entity_id, component_type))

    def apply(self) -> None:
        while self._queue:
            command = self._queue.popleft()
            command.apply(self._world)

    def clear(self) -> None:
        self._queue.clear()
