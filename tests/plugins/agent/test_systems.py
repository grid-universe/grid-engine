from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.core.intents import StopStepIntent
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.agent.systems import validate_action_agent_system
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_validate_action_agent_system_accepts_positioned_agents() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Agent())
    world.resources.set(AgentAction, AgentAction(WaitAction(), agent_id))

    validate_action_agent_system(world)

    assert world.intents.get(StopStepIntent) == []


def test_validate_action_agent_system_stops_invalid_agents() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(0, 0))
    world.resources.set(AgentAction, AgentAction(WaitAction(), entity_id))

    validate_action_agent_system(world)

    assert world.intents.get(StopStepIntent) == [StopStepIntent()]


def test_validate_action_agent_system_stops_agents_without_position() -> None:
    world = make_world()
    agent_id = add_entity(world, None, Agent())
    world.resources.set(AgentAction, AgentAction(WaitAction(), agent_id))

    validate_action_agent_system(world)

    assert world.intents.get(StopStepIntent) == [StopStepIntent()]
