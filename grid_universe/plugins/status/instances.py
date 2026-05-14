from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.status.components import TimeLimit, UsageLimit


def spawn_status_effect(
    world: World,
    source_id: EntityID,
    *components: object,
) -> EntityID:
    effect_id = world.create_entity()
    for component in components:
        world.add_component(effect_id, component)
    for component_type in (TimeLimit, UsageLimit):
        limit = world.get(source_id, component_type)
        if limit is not None:
            world.add_component(effect_id, limit)
    return effect_id
