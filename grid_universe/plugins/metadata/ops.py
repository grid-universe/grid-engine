from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.metadata.components import EntityPublishedState, Group, Tags
from grid_universe.plugins.metadata.resources import WorldPublishedState


def add_tag(world: World, entity_id: EntityID, value: str) -> None:
    current = world.get(entity_id, Tags)
    if current is not None and value in current.values:
        return

    values = frozenset({value}) if current is None else current.values | {value}
    world.set_component(entity_id, Tags, Tags(values))


def remove_tag(world: World, entity_id: EntityID, value: str) -> None:
    current = world.get(entity_id, Tags)
    if current is None or value not in current.values:
        return
    values = current.values - {value}
    if values:
        world.set_component(entity_id, Tags, Tags(values))
    else:
        world.remove_component(entity_id, Tags)


def set_group(world: World, entity_id: EntityID, name: str, value: str) -> None:
    world.set_component(entity_id, Group, Group(name=name, value=value))


def remove_group(world: World, entity_id: EntityID, name: str) -> None:
    group = world.get(entity_id, Group)
    if group is not None and group.name == name:
        world.remove_component(entity_id, Group)


def publish_entity_state(
    world: World, entity_id: EntityID, key: str, value: object
) -> None:
    current = world.get(entity_id, EntityPublishedState)
    if current is None:
        world.set_component(
            entity_id, EntityPublishedState, EntityPublishedState({key: value})
        )
        return
    current.values[key] = value


def publish_entity_state_default(
    world: World, entity_id: EntityID, key: str, value: object
) -> None:
    current = world.get(entity_id, EntityPublishedState)
    if current is not None and key in current.values:
        return
    publish_entity_state(world, entity_id, key, value)


def remove_entity_state(world: World, entity_id: EntityID, key: str) -> None:
    current = world.get(entity_id, EntityPublishedState)
    if current is None or key not in current.values:
        return
    del current.values[key]
    if not current.values:
        world.remove_component(entity_id, EntityPublishedState)


def publish_world_state(world: World, key: str, value: object) -> None:
    world.resources.get(WorldPublishedState).values[key] = value
