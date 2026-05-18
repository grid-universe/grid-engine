from grid_universe.core.world import World
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
)
from grid_universe.plugins.objective.resources import ObjectiveState, Objectives


def register_objective_state(
    world: World,
    name: str,
    state_type: type[ObjectiveState],
) -> None:
    world.resources.get(Objectives).states[name] = world.resources.get(state_type)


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
