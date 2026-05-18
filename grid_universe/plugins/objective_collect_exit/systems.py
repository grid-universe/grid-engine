from grid_universe.core.query import has_component_pair
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
    publish_world_state,
)
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_collect_exit.resources import (
    CollectExitObjectiveState,
)
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.overlap.events import EntityOverlapped
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.terminal.intents import WinIntent


def evaluate_collect_exit_objective_system(world: World) -> None:
    state = world.resources.get(CollectExitObjectiveState)
    if not state.enabled:
        return
    for event in world.events.read(
        ItemCollected, "grid.objective_collect_exit.collect"
    ):
        if world.has(event.item_id, Required):
            state.collected_ids.add(event.item_id)
    if set(world.components(Required)) <= state.collected_ids:
        state.collected = True
    if state.collected and _agent_reached_exit(world):
        world.intents.emit(WinIntent())


def _agent_reached_exit(world: World) -> bool:
    return any(
        has_component_pair(world, event.first_id, event.second_id, Agent, Exit)
        for event in world.events.read(
            EntityOverlapped, "grid.objective_collect_exit.exit"
        )
    )


def publish_state_system(world: World) -> None:
    if world.resources.get(CollectExitObjectiveState).enabled:
        publish_world_state(world, "objective", "collect_exit")
    for entity_id in world.components(Required):
        add_tag(world, entity_id, "required")
        publish_entity_state(world, entity_id, "item_type", "core")
