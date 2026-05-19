from grid_universe.core.schedule import StopStep
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.clock.messages import TurnLimitReached
from grid_universe.plugins.damage.components import Dead
from grid_universe.plugins.damage.messages import EntityDied
from grid_universe.plugins.metadata.ops import (
    publish_world_state,
)
from grid_universe.plugins.movement.intents import CancelMoveContinuationIntent
from grid_universe.plugins.terminal.intents import LoseIntent, WinIntent
from grid_universe.plugins.terminal.resources import TerminalState

LOSE_ON_AGENT_DIED_READER = "grid.terminal.lose_dead"
LOSE_ON_TURN_LIMIT_READER = "grid.terminal.lose_turn_limit"


def guard_terminal_step_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    if terminal.win or terminal.lose:
        raise StopStep()

    context = world.resources.get(AgentAction)
    if world.has(context.agent_id, Dead):
        terminal.lose = True
        raise StopStep()


def lose_on_agent_died_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if any(
        message.entity_id == context.agent_id
        for message in world.messages.read(EntityDied, LOSE_ON_AGENT_DIED_READER)
    ):
        world.intents.emit(LoseIntent())


def lose_on_turn_limit_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    if not terminal.win and world.messages.read(
        TurnLimitReached, LOSE_ON_TURN_LIMIT_READER
    ):
        terminal.lose = True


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
