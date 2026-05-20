import pytest

from grid_universe.core.schedule import StopStep
from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.damage.components import Dead
from grid_universe.plugins.damage.messages import EntityDied
from grid_universe.plugins.loss_agent_death.systems import (
    guard_dead_agent_system,
    lose_on_agent_death_system,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.terminal.intents import LoseIntent
from grid_universe.plugins.terminal.resources import TerminalState
from tests.plugins.helpers import add_entity, make_world


def test_lose_on_agent_death_system_emits_lose_intent_for_agent_death() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    world.resources.add(AgentAction(WaitAction(), agent_id))
    world.messages.emit(EntityDied(agent_id))

    lose_on_agent_death_system(world)

    assert world.intents.get(LoseIntent) == [LoseIntent()]


def test_lose_on_agent_death_system_ignores_non_agent_deaths() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    other_id = add_entity(world, Position(1, 0), Dead())
    world.resources.add(AgentAction(WaitAction(), agent_id))
    world.messages.emit(EntityDied(other_id))

    lose_on_agent_death_system(world)

    assert world.intents.get(LoseIntent) == []


def test_guard_dead_agent_system_marks_loss_and_stops() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent(), Dead())
    world.resources.add(AgentAction(WaitAction(), agent_id))

    with pytest.raises(StopStep):
        guard_dead_agent_system(world)

    assert world.resources.get(TerminalState).lose
