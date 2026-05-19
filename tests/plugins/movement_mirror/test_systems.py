from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import MoveBudget
from grid_universe.plugins.movement_mirror.resources import MirrorMove, MirrorMoveState
from grid_universe.plugins.movement_mirror.systems import (
    continue_mirror_moves_system,
    start_mirror_moves_system,
)
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_mirror_planner_emits_first_move_and_tracks_remaining_budget() -> None:
    world = make_world(movement="mirror")
    agent_id = add_entity(world, Position(1, 1))
    world.resources.add(AgentAction(MoveAction("left"), agent_id))
    world.resources.get(MoveBudget).count = 2

    start_mirror_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(2, 1), require_agent=True)
    ]
    assert world.resources.get(MirrorMoveState).pending == {
        agent_id: MirrorMove(MoveAction("left"), remaining_steps=1)
    }


def test_mirror_planner_emits_single_move_without_pending_budget() -> None:
    world = make_world(movement="mirror")
    agent_id = add_entity(world, Position(1, 1))
    world.resources.add(AgentAction(MoveAction("left"), agent_id))

    start_mirror_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(2, 1), require_agent=True)
    ]
    assert world.resources.get(MirrorMoveState).pending == {}


def test_mirror_continuation_emits_next_move() -> None:
    world = make_world(movement="mirror")
    agent_id = add_entity(world, Position(2, 1))
    world.resources.get(MirrorMoveState).pending[agent_id] = MirrorMove(
        MoveAction("left"), remaining_steps=1
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(1, 1), Position(2, 1)))

    continue_mirror_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(3, 1), require_agent=True)
    ]
    assert world.resources.get(MirrorMoveState).pending == {}


def test_mirror_planner_ignores_missing_position_or_empty_budget() -> None:
    world = make_world(movement="mirror")
    agent_id = add_entity(world, None)
    world.resources.add(AgentAction(MoveAction("left"), agent_id))

    start_mirror_moves_system(world)

    assert world.intents.get(MoveIntent) == []

    world = make_world(movement="mirror")
    agent_id = add_entity(world, Position(1, 1))
    world.resources.add(AgentAction(MoveAction("left"), agent_id))
    world.resources.get(MoveBudget).count = 0

    start_mirror_moves_system(world)

    assert world.intents.get(MoveIntent) == []


def test_mirror_continuation_keeps_remaining_steps_and_stops_when_blocked() -> None:
    world = make_world(movement="mirror")
    agent_id = add_entity(world, Position(2, 1))
    world.resources.get(MirrorMoveState).pending[agent_id] = MirrorMove(
        MoveAction("left"), remaining_steps=2
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(1, 1), Position(2, 1)))

    continue_mirror_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(3, 1), require_agent=True)
    ]
    assert world.resources.get(MirrorMoveState).pending == {
        agent_id: MirrorMove(MoveAction("left"), remaining_steps=1)
    }

    world.messages.clear()
    world.messages.emit(MoveBlocked(agent_id, Position(2, 1), Position(3, 1)))
    continue_mirror_moves_system(world)

    assert world.resources.get(MirrorMoveState).pending == {}
