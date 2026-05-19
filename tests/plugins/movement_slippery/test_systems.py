from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement_slippery.resources import (
    SlipperyMove,
    SlipperyMoveState,
)
from grid_universe.plugins.movement_slippery.systems import (
    continue_slippery_moves_system,
    start_slippery_moves_system,
)
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_slippery_planner_emits_first_slide_move() -> None:
    world = make_world(width=4, height=1, movement="slippery")
    agent_id = add_entity(world, Position(0, 0))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(1, 0), require_agent=True)
    ]
    assert world.resources.get(SlipperyMoveState).pending == {
        agent_id: SlipperyMove(MoveAction("right"))
    }


def test_slippery_continuation_emits_next_slide_move() -> None:
    world = make_world(width=4, height=1, movement="slippery")
    agent_id = add_entity(world, Position(1, 0))
    world.resources.get(SlipperyMoveState).pending[agent_id] = SlipperyMove(
        MoveAction("right")
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(0, 0), Position(1, 0)))

    continue_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(2, 0), require_agent=True)
    ]


def test_slippery_continuation_stops_at_boundary() -> None:
    world = make_world(width=2, height=1, movement="slippery")
    agent_id = add_entity(world, Position(1, 0))
    world.resources.get(SlipperyMoveState).pending[agent_id] = SlipperyMove(
        MoveAction("right")
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(0, 0), Position(1, 0)))

    continue_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(SlipperyMoveState).pending == {}


def test_slippery_continuation_delegates_blocking_to_move_resolution() -> None:
    world = make_world(width=4, height=1, movement="slippery")
    agent_id = add_entity(world, Position(2, 0))
    add_entity(world, Position(3, 0), Blocking())
    world.resources.get(SlipperyMoveState).pending[agent_id] = SlipperyMove(
        MoveAction("right")
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(1, 0), Position(2, 0)))

    continue_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(3, 0), require_agent=True)
    ]
    assert world.resources.get(SlipperyMoveState).pending == {
        agent_id: SlipperyMove(MoveAction("right"))
    }


def test_slippery_continuation_stops_after_blocked_move() -> None:
    world = make_world(width=4, height=1, movement="slippery")
    agent_id = add_entity(world, Position(2, 0))
    world.resources.get(SlipperyMoveState).pending[agent_id] = SlipperyMove(
        MoveAction("right")
    )
    world.messages.emit(MoveBlocked(agent_id, Position(2, 0), Position(3, 0)))

    continue_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(SlipperyMoveState).pending == {}


def test_slippery_planner_delegates_immediate_blocking_to_move_resolution() -> None:
    world = make_world(width=2, height=1, movement="slippery")
    agent_id = add_entity(world, Position(0, 0))
    add_entity(world, Position(1, 0), Blocking())
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(1, 0), require_agent=True)
    ]
    assert world.resources.get(SlipperyMoveState).pending == {
        agent_id: SlipperyMove(MoveAction("right"))
    }


def test_slippery_planner_ignores_empty_budget_missing_position_and_boundary() -> None:
    world = make_world(width=2, height=1, movement="slippery")
    agent_id = add_entity(world, Position(0, 0))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))
    world.resources.get(SlipperyMoveState).pending[agent_id] = SlipperyMove(
        MoveAction("right")
    )
    from grid_universe.plugins.movement.resources import MoveBudget

    world.resources.get(MoveBudget).count = 0

    start_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(SlipperyMoveState).pending == {}

    world = make_world(width=2, height=1, movement="slippery")
    agent_id = add_entity(world, None)
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == []

    world = make_world(width=2, height=1, movement="slippery")
    agent_id = add_entity(world, Position(1, 0))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_slippery_moves_system(world)

    assert world.intents.get(MoveIntent) == []
