from typing import Protocol

from grid_universe.core.world import World
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
    publish_world_state,
)


class ObjectiveState(Protocol):
    enabled: bool


def publish_objective(
    world: World, state_type: type[ObjectiveState], name: str
) -> None:
    if world.resources.get(state_type).enabled:
        publish_world_state(world, "objective", name)


def publish_marked_item_metadata(
    world: World,
    marker_type: type[object],
    *,
    tag: str,
    item_type: str,
) -> None:
    for entity_id in world.components(marker_type):
        add_tag(world, entity_id, tag)
        publish_entity_state(world, entity_id, "item_type", item_type)
