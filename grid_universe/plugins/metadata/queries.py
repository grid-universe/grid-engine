from collections.abc import Mapping

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.metadata.components import (
    EntityPublishedState,
    EntityRef,
    EntityRefs,
)

PublishedValue = object
PublishedEntity = dict[str, PublishedValue]
PublishedValues = Mapping[str, object]


def published_entity_states(world: World) -> dict[EntityID, PublishedValues]:
    return {
        entity_id: dict(state.values)
        for entity_id, state in world.components(EntityPublishedState).items()
    }


def expand_published_entity(
    entity_id: EntityID,
    entity_states: Mapping[EntityID, PublishedValues],
    *,
    seen: frozenset[EntityID] = frozenset(),
) -> PublishedEntity:
    if entity_id in seen:
        return {"id": entity_id}
    values = entity_states.get(entity_id)
    if values is None:
        return {"id": entity_id}
    expanded: PublishedEntity = {"id": entity_id}
    expanded.update(
        expand_published_mapping(values, entity_states, seen=seen | {entity_id})
    )
    return expanded


def expand_published_mapping(
    values: Mapping[str, object],
    entity_states: Mapping[EntityID, PublishedValues],
    *,
    seen: frozenset[EntityID] = frozenset(),
) -> PublishedEntity:
    return {
        key: _expand_published_value(value, entity_states, seen=seen)
        for key, value in sorted(values.items())
    }


def _expand_published_value(
    value: object,
    entity_states: Mapping[EntityID, PublishedValues],
    *,
    seen: frozenset[EntityID],
) -> PublishedValue:
    if isinstance(value, EntityRef):
        return expand_published_entity(value.id, entity_states, seen=seen)
    if isinstance(value, EntityRefs):
        return tuple(
            expand_published_entity(entity_id, entity_states, seen=seen)
            for entity_id in value.ids
        )
    if isinstance(value, tuple):
        return tuple(
            _expand_published_value(item, entity_states, seen=seen) for item in value
        )
    if isinstance(value, dict):
        return expand_published_mapping(value, entity_states, seen=seen)
    return value
