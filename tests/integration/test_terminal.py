from grid_universe.env import Action
from grid_universe.gridstate.factories import create_agent, create_exit
from grid_universe.plugins.damage.components import Dead
from grid_universe.plugins.terminal.resources import TerminalState

from tests.integration.helpers import (
    entity_id,
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_terminal_worlds_ignore_later_actions() -> None:
    gridstate = grid(3, 1, objectives=("exit",))
    agent = create_agent()
    exit_tile = create_exit()
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), exit_tile)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)
    assert terminal_state(world).win

    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert terminal_state(world).win


def test_turn_limit_sets_loss_after_last_allowed_step() -> None:
    gridstate = grid(3, 1, turn_limit=1)
    agent = create_agent()
    gridstate.add((0, 0), agent)

    world = step_agent(world_from(gridstate), agent, Action.WAIT)

    assert terminal_state(world).lose


def test_dead_agent_action_is_ignored() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    gridstate.add((0, 0), agent)
    world = world_from(gridstate)
    world.add_component(entity_id(agent), Dead())

    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert world.resources.get(TerminalState).lose
