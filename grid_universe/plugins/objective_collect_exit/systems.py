from grid_universe.core.world import World
from grid_universe.plugins.objective.commands import (
    publish_marked_item_metadata,
    publish_objective,
)
from grid_universe.plugins.objective.queries import (
    agent_reached_marker,
    collect_marked_items,
    marked_items_collected,
)
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_collect_exit.resources import (
    CollectExitObjectiveState,
)
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.terminal.intents import WinIntent


def evaluate_collect_exit_objective_system(world: World) -> None:
    state = world.resources.get(CollectExitObjectiveState)
    if not state.enabled:
        return
    collect_marked_items(
        world,
        state.collected_ids,
        "grid.objective_collect_exit.collect",
        Required,
    )
    if marked_items_collected(world, state.collected_ids, Required):
        state.collected = True
    if state.collected and agent_reached_marker(
        world,
        "grid.objective_collect_exit.exit",
        Exit,
    ):
        world.intents.emit(WinIntent())


def publish_state_system(world: World) -> None:
    publish_objective(world, CollectExitObjectiveState, "collect_exit")
    publish_marked_item_metadata(
        world,
        Required,
        tag="required",
        item_type="core",
    )
