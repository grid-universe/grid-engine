from grid_universe.core.world import World
from grid_universe.plugins.objective.commands import (
    publish_marked_item_metadata,
    publish_objective,
)
from grid_universe.plugins.objective.queries import (
    collect_marked_items,
    marked_items_collected,
)
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.terminal.intents import WinIntent


def evaluate_collect_objective_system(world: World) -> None:
    state = world.resources.get(CollectObjectiveState)
    if not state.enabled or state.completed:
        return
    collect_marked_items(
        world,
        state.collected_ids,
        "grid.objective_collect.evaluate",
        Required,
    )
    if marked_items_collected(world, state.collected_ids, Required):
        state.completed = True
        world.intents.emit(WinIntent())


def publish_metadata_system(world: World) -> None:
    publish_objective(world, CollectObjectiveState, "collect")
    publish_marked_item_metadata(
        world,
        Required,
        tag="required",
        item_type="core",
    )
