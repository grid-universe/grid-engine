from grid_universe.core.world import World
from grid_universe.plugins.objective.commands import (
    publish_marked_item_metadata,
    register_objective_state,
)
from grid_universe.plugins.objective_collect.queries import (
    collect_required_items,
    required_items_collected,
)
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState


def evaluate_collect_objective_system(world: World) -> None:
    state = world.resources.get(CollectObjectiveState)
    if not state.enabled or state.satisfied:
        return
    collect_required_items(
        world,
        state.collected_ids,
        "grid.objective_collect.evaluate",
    )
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
