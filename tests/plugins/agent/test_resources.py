from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.agent.resources import AgentAction


def test_action_context_stores_current_action_and_agent() -> None:
    action = WaitAction()

    assert AgentAction(action, 7).action is action
    assert AgentAction(action, 7).agent_id == 7
