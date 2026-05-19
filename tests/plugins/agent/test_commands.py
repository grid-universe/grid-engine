from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.agent.commands import submit_agent_action
from grid_universe.plugins.agent.resources import AgentAction
from tests.plugins.helpers import make_world


def test_submit_agent_action_sets_current_action_context() -> None:
    world = make_world()
    action = WaitAction()

    submit_agent_action(world, 7, action)

    context = world.resources.get(AgentAction)
    assert context.action is action
    assert context.agent_id == 7
