from grid_universe.env import Action
from grid_universe.plugins.damage.components import Dead
from grid_universe.plugins.terminal.resources import TerminalState

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_terminal_worlds_ignore_later_actions() -> None:
    builder = grid(3, 1, objectives=("exit",))
    agent = builder.add_agent((0, 0)).last_entity_id
    builder.add_exit((1, 0))

    world = step_agent(world_from(builder), agent, Action.RIGHT)
    assert terminal_state(world).win

    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert terminal_state(world).win


def test_turn_limit_sets_loss_after_last_allowed_step() -> None:
    builder = grid(3, 1, turn_limit=1)
    agent = builder.add_agent((0, 0)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.WAIT)

    assert terminal_state(world).lose


def test_dead_agent_action_is_ignored() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    world = world_from(builder)
    world.add_component(agent, Dead())

    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (0, 0)
    assert world.resources.get(TerminalState).lose
