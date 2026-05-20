from grid_universe.core.world import World
from grid_universe.plugins.clock.messages import TurnLimitReached
from grid_universe.plugins.terminal.resources import TerminalState

TURN_LIMIT_READER = "grid.loss_turn_limit.turn_limit"


def lose_on_turn_limit_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    if terminal.win:
        return
    if world.messages.read(TurnLimitReached, TURN_LIMIT_READER):
        terminal.lose = True
