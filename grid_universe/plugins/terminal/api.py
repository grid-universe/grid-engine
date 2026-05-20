from grid_universe.core.world import World
from grid_universe.plugins.terminal.resources import TerminalState


def set_terminal_state(
    world: World,
    *,
    win: bool = False,
    lose: bool = False,
    message: str | None = None,
) -> None:
    world.resources.set(TerminalState, TerminalState(win, lose, message))


def set_terminal_message(world: World, message: str | None) -> None:
    world.resources.get_or_add(TerminalState).message = message


__all__ = ["set_terminal_message", "set_terminal_state"]
