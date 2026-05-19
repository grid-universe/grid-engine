from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import MoveBudget
from grid_universe.plugins.movement_gravity.resources import (
    GravityMove,
    GravityMoveState,
)
from grid_universe.plugins.movement_gravity.systems import (
    continue_gravity_moves_system,
    start_gravity_moves_system,
)
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_gravity_planner_emits_first_action_move_and_tracks_state() -> None:
    world = make_world(width=4, height=3, movement="gravity")
    agent_id = add_entity(world, Position(0, 0))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_gravity_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(1, 0), require_agent=True)
    ]
    assert world.resources.get(GravityMoveState).pending == {
        agent_id: GravityMove(MoveAction("right"), remaining_action_steps=1)
    }


def test_gravity_continuation_emits_fall_move_until_floor() -> None:
    world = make_world(width=4, height=3, movement="gravity")
    agent_id = add_entity(world, Position(1, 0))
    world.resources.get(GravityMoveState).pending[agent_id] = GravityMove(
        MoveAction("right"), remaining_action_steps=1
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(0, 0), Position(1, 0)))

    continue_gravity_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(1, 1), require_agent=True)
    ]
    assert world.resources.get(GravityMoveState).pending == {
        agent_id: GravityMove(MoveAction("right"), remaining_action_steps=1)
    }


def test_gravity_continuation_stops_above_blocking_tiles() -> None:
    world = make_world(width=4, height=3, movement="gravity")
    agent_id = add_entity(world, Position(1, 1))
    add_entity(world, Position(1, 2), Blocking())
    world.resources.get(GravityMoveState).pending[agent_id] = GravityMove(
        MoveAction("right"), remaining_action_steps=1
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(1, 0), Position(1, 1)))

    continue_gravity_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(GravityMoveState).pending == {}


def test_gravity_planner_emits_no_move_when_initial_move_is_blocked() -> None:
    world = make_world(width=2, height=2, movement="gravity")
    agent_id = add_entity(world, Position(0, 0))
    add_entity(world, Position(1, 0), Blocking())
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_gravity_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(GravityMoveState).pending == {}


def test_gravity_planner_ignores_missing_position_or_empty_budget() -> None:
    world = make_world(width=2, height=2, movement="gravity")
    agent_id = add_entity(world, None)
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_gravity_moves_system(world)

    assert world.intents.get(MoveIntent) == []

    world = make_world(width=2, height=2, movement="gravity")
    agent_id = add_entity(world, Position(0, 0))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))
    world.resources.get(MoveBudget).count = 0

    start_gravity_moves_system(world)

    assert world.intents.get(MoveIntent) == []


def test_gravity_continuation_resumes_action_after_fall_and_stops_on_block() -> None:
    world = make_world(width=5, height=2, movement="gravity")
    agent_id = add_entity(world, Position(1, 1))
    world.resources.get(GravityMoveState).pending[agent_id] = GravityMove(
        MoveAction("right"), remaining_action_steps=2
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(1, 0), Position(1, 1)))

    continue_gravity_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(2, 1), require_agent=True)
    ]

    world.messages.clear()
    world.messages.emit(MoveBlocked(agent_id, Position(1, 1), Position(2, 1)))
    continue_gravity_moves_system(world)

    assert world.resources.get(GravityMoveState).pending == {}
