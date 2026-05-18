from grid_universe.core.intents import StopStepIntent
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.clock.events import TurnLimitReached
from grid_universe.plugins.damage.components import Dead
from grid_universe.plugins.damage.events import EntityDied
from grid_universe.plugins.metadata.commands import (
    publish_world_state,
)
from grid_universe.plugins.terminal.intents import LoseIntent, WinIntent
from grid_universe.plugins.terminal.resources import TerminalState


def guard_terminal_step_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    if terminal.win or terminal.lose:
        world.intents.emit(StopStepIntent())
        return

    context = world.resources.get(AgentAction)
    if world.has(context.agent_id, Dead):
        terminal.lose = True
        world.intents.emit(StopStepIntent())


def lose_on_agent_died_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if any(
        event.entity_id == context.agent_id
        for event in world.events.read(EntityDied, "grid.terminal.lose_dead")
    ):
        world.intents.emit(LoseIntent())


def lose_on_turn_limit_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    if not terminal.win and world.events.read(
        TurnLimitReached, "grid.terminal.lose_turn_limit"
    ):
        world.intents.emit(LoseIntent())


def apply_terminal_intents_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    if world.intents.drain(LoseIntent):
        terminal.lose = True
    if not terminal.lose and world.intents.drain(WinIntent):
        terminal.win = True


def publish_state_system(world: World) -> None:
    terminal = world.resources.get(TerminalState)
    phase = "ongoing"
    if terminal.win:
        phase = "win"
    elif terminal.lose:
        phase = "lose"
    publish_world_state(world, "phase", phase)
    publish_world_state(world, "message", terminal.message or "")
