from collections.abc import MutableSet

from grid_universe.core.entity import EntityID
from grid_universe.core.query import has_component_pair
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.overlap.events import EntityOverlapped
from grid_universe.plugins.pickup.events import ItemCollected


def collect_marked_items(
    world: World,
    collected_ids: MutableSet[EntityID],
    reader_id: str,
    marker_type: type[object],
) -> None:
    for event in world.events.read(ItemCollected, reader_id):
        if world.has(event.item_id, marker_type):
            collected_ids.add(event.item_id)


def marked_items_collected(
    world: World,
    collected_ids: set[EntityID],
    marker_type: type[object],
) -> bool:
    return set(world.components(marker_type)) <= collected_ids


def agent_reached_marker(
    world: World,
    reader_id: str,
    marker_type: type[object],
) -> bool:
    return any(
        has_component_pair(world, event.first_id, event.second_id, Agent, marker_type)
        for event in world.events.read(EntityOverlapped, reader_id)
    )
