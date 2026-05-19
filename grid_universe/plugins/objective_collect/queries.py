from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.objective_collect.components import Required


def required_items_collected(
    world: World,
    collected_ids: set[EntityID],
) -> bool:
    return set(world.components(Required)) <= collected_ids
