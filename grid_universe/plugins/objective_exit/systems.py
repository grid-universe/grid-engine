from grid_universe.core.query import has_component_pair
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.metadata.commands import (
    publish_world_state,
)
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.objective_exit.resources import ExitObjectiveState
from grid_universe.plugins.overlap.events import EntityOverlapped
from grid_universe.plugins.terminal.intents import WinIntent


def evaluate_exit_objective_system(world: World) -> None:
    if not world.resources.get(ExitObjectiveState).enabled:
        return
    if any(
        has_component_pair(world, event.first_id, event.second_id, Agent, Exit)
        for event in world.events.read(EntityOverlapped, "grid.objective_exit.evaluate")
    ):
        world.intents.emit(WinIntent())


def publish_state_system(world: World) -> None:
    if world.resources.get(ExitObjectiveState).enabled:
        publish_world_state(world, "objective", "exit")
