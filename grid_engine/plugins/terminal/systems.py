from grid_engine.core.schedule import StopStep
from grid_engine.core.world import World
from grid_engine.plugins.metadata.ops import (
    publish_world_state,
)
from grid_engine.plugins.movement.intents import CancelMoveContinuationIntent
from grid_engine.plugins.terminal.intents import LoseIntent, WinIntent
from grid_engine.plugins.terminal.resources import TerminalState


def guard_terminal_step_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    if terminal.win or terminal.lose:
        raise StopStep()


def apply_terminal_intents_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    lose = bool(world.intents.drain(LoseIntent))
    win = bool(world.intents.drain(WinIntent))
    if lose:
        terminal.lose = True
    if win and not terminal.lose:
        terminal.win = True
    if lose or win:
        world.intents.emit(CancelMoveContinuationIntent())


def publish_state_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    phase = "ongoing"
    if terminal.win:
        phase = "win"
    elif terminal.lose:
        phase = "lose"
    publish_world_state(world, "phase", phase)
    publish_world_state(world, "message", terminal.message or "")
