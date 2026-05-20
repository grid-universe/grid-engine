from __future__ import annotations

from copy import deepcopy
from typing import Any, TypeVar

from grid_universe.core.commands import Commands
from grid_universe.core.entity import EntityAllocator, EntityID
from grid_universe.core.intents import IntentBus
from grid_universe.core.messages import MessageBus
from grid_universe.core.resources import Resources

T = TypeVar("T")


class World:
    def __init__(self) -> None:
        self.entities: set[EntityID] = set()
        self.allocator = EntityAllocator()
        self.resources = Resources()
        self.messages = MessageBus()
        self.intents = IntentBus()
        self.commands = Commands(self)
        self._components: dict[type[Any], dict[EntityID, Any]] = {}

    def clone(self) -> World:
        cloned = World()
        cloned.entities = set(self.entities)
        cloned.allocator = deepcopy(self.allocator)
        cloned.resources = deepcopy(self.resources)
        cloned._components = deepcopy(self._components)
        return cloned

    def clear_content(self) -> None:
        self.entities.clear()
        self.allocator = EntityAllocator()
        self.commands.clear()
        self._components.clear()

    def clear_transient_state(self) -> None:
        self.messages.clear()
        self.intents.clear()
        self.commands.clear()

    def create_entity(self) -> EntityID:
        entity_id = self.allocator.create()
        self.entities.add(entity_id)
        return entity_id

    def spawn(
        self,
        *components: object,
        entity_id: EntityID | None = None,
    ) -> EntityID:
        resolved_id = self.create_entity() if entity_id is None else entity_id
        if entity_id is not None and entity_id in self.entities:
            raise ValueError(f"EntityID {entity_id} already exists")
        self.add_components(resolved_id, *components)
        return resolved_id

    def reserve_entity(self, entity_id: EntityID) -> None:
        self.entities.add(entity_id)
        self.allocator.reserve(entity_id)

    def add_components(self, entity_id: EntityID, *components: object) -> None:
        self.reserve_entity(entity_id)
        for component in components:
            self._components.setdefault(type(component), {})[entity_id] = component

    def add_component(self, entity_id: EntityID, component: object) -> None:
        self.add_components(entity_id, component)

    def set_component(
        self, entity_id: EntityID, component_type: type[T], component: T
    ) -> None:
        self.reserve_entity(entity_id)
        self._components.setdefault(component_type, {})[entity_id] = component

    def remove_component(
        self, entity_id: EntityID, component_type: type[object]
    ) -> None:
        store = self._components.get(component_type)
        if store is None:
            return
        store.pop(entity_id, None)

    def get(self, entity_id: EntityID, component_type: type[T]) -> T | None:
        store = self._components.get(component_type)
        if store is None:
            return None
        return store.get(entity_id)

    def has(self, entity_id: EntityID, component_type: type[object]) -> bool:
        return entity_id in self.components(component_type)

    def components(self, component_type: type[T]) -> dict[EntityID, T]:
        return self._components.setdefault(component_type, {})

    def _remove_entity(self, entity_id: EntityID) -> None:
        self.entities.discard(entity_id)
        for store in self._components.values():
            store.pop(entity_id, None)
