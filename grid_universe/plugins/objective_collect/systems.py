from grid_universe.core.world import World
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
    publish_world_state,
)
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.terminal.intents import WinIntent


def evaluate_collect_objective_system(world: World) -> None:
    state = world.resources.get(CollectObjectiveState)
    if not state.enabled or state.completed:
        return
    for event in world.events.read(ItemCollected, "grid.objective_collect.evaluate"):
        if world.has(event.item_id, Required):
            state.collected_ids.add(event.item_id)
    if set(world.components(Required)) <= state.collected_ids:
        state.completed = True
        world.intents.emit(WinIntent())


def publish_metadata_system(world: World) -> None:
    if world.resources.get(CollectObjectiveState).enabled:
        publish_world_state(world, "objective", "collect")
    for entity_id in world.components(Required):
        add_tag(world, entity_id, "required")
        publish_entity_state(world, entity_id, "item_type", "core")
