from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import MoveBudget
from grid_universe.plugins.movement_cardinal.resources import (
    CardinalMove,
    CardinalMoveState,
)
from grid_universe.plugins.movement_cardinal.systems import (
    continue_cardinal_moves_system,
    start_cardinal_moves_system,
)
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_cardinal_planner_emits_first_move_and_tracks_remaining_budget() -> None:
    world = make_world(movement="cardinal")
    agent_id = add_entity(world, Position(1, 1))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))
    world.resources.get(MoveBudget).count = 2

    start_cardinal_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(2, 1), require_agent=True)
    ]
    assert world.resources.get(CardinalMoveState).pending == {
        agent_id: CardinalMove(MoveAction("right"), remaining_steps=1)
    }


def test_cardinal_continuation_emits_next_move() -> None:
    world = make_world(movement="cardinal")
    agent_id = add_entity(world, Position(2, 1))
    world.resources.get(CardinalMoveState).pending[agent_id] = CardinalMove(
        MoveAction("right"), remaining_steps=1
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(1, 1), Position(2, 1)))

    continue_cardinal_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(3, 1), require_agent=True)
    ]
    assert world.resources.get(CardinalMoveState).pending == {}


def test_cardinal_planner_ignores_missing_position_or_empty_budget() -> None:
    world = make_world(movement="cardinal")
    agent_id = add_entity(world, None)
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_cardinal_moves_system(world)

    assert world.intents.get(MoveIntent) == []

    world = make_world(movement="cardinal")
    agent_id = add_entity(world, Position(1, 1))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))
    world.resources.get(MoveBudget).count = 0

    start_cardinal_moves_system(world)

    assert world.intents.get(MoveIntent) == []


def test_cardinal_continuation_keeps_remaining_steps_and_stops_when_blocked() -> None:
    world = make_world(movement="cardinal")
    agent_id = add_entity(world, Position(2, 1))
    world.resources.get(CardinalMoveState).pending[agent_id] = CardinalMove(
        MoveAction("right"), remaining_steps=2
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(1, 1), Position(2, 1)))

    continue_cardinal_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(3, 1), require_agent=True)
    ]
    assert world.resources.get(CardinalMoveState).pending == {
        agent_id: CardinalMove(MoveAction("right"), remaining_steps=1)
    }

    world.messages.clear()
    world.messages.emit(MoveBlocked(agent_id, Position(2, 1), Position(3, 1)))
    continue_cardinal_moves_system(world)

    assert world.resources.get(CardinalMoveState).pending == {}
