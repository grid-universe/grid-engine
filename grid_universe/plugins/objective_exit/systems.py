from grid_universe.core.world import World
from grid_universe.plugins.objective.commands import publish_objective
from grid_universe.plugins.objective.queries import agent_reached_marker
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.objective_exit.resources import ExitObjectiveState
from grid_universe.plugins.terminal.intents import WinIntent


def evaluate_exit_objective_system(world: World) -> None:
    if not world.resources.get(ExitObjectiveState).enabled:
        return
    if agent_reached_marker(world, "grid.objective_exit.evaluate", Exit):
        world.intents.emit(WinIntent())


def publish_state_system(world: World) -> None:
    publish_objective(world, ExitObjectiveState, "exit")
