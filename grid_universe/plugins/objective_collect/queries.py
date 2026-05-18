from collections.abc import MutableSet

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.pickup.events import ItemCollected


def collect_required_items(
    world: World,
    collected_ids: MutableSet[EntityID],
    reader_id: str,
) -> None:
    for event in world.events.read(ItemCollected, reader_id):
        if world.has(event.item_id, Required):
            collected_ids.add(event.item_id)


def required_items_collected(
    world: World,
    collected_ids: set[EntityID],
) -> bool:
    return set(world.components(Required)) <= collected_ids
