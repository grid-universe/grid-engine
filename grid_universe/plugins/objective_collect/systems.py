from grid_universe.core.world import World
from grid_universe.plugins.objective.ops import (
    publish_marked_item_metadata,
    register_objective_state,
)
from grid_universe.plugins.objective_collect.queries import required_items_collected
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.pickup.messages import ItemCollected

EVALUATE_COLLECT_OBJECTIVE_READER = "grid.objective_collect.evaluate"


def evaluate_collect_objective_system(world: World) -> None:
    state = world.resources.get(CollectObjectiveState)
    if not state.enabled or state.satisfied:
        return
    for message in world.messages.read(
        ItemCollected, EVALUATE_COLLECT_OBJECTIVE_READER
    ):
        if world.has(message.item_id, Required):
            state.collected_ids.add(message.item_id)
    if required_items_collected(world, state.collected_ids):
        state.satisfied = True


def publish_metadata_system(world: World) -> None:
    register_objective_state(world, "collect", CollectObjectiveState)
    publish_marked_item_metadata(
        world,
        Required,
        tag="required",
        item_type="core",
    )
