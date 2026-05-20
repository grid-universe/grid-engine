from grid_engine.core.entity import EntityID
from grid_engine.core.world import World


def has_component_pair(
    world: World,
    first_id: EntityID,
    second_id: EntityID,
    first_type: type[object],
    second_type: type[object],
) -> bool:
    return (
        world.has(first_id, first_type)
        and world.has(second_id, second_type)
        or world.has(first_id, second_type)
        and world.has(second_id, first_type)
    )
