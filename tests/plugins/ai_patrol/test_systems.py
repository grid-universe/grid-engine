from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.ai_patrol.resources import PatrolMove, PatrolMoveState
from grid_universe.plugins.ai_patrol.systems import (
    continue_patrol_moves_system,
    bounce_blocked_patrols_system,
    start_patrol_moves_system,
)
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.systems import block_move_intents_system
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.systems import (
    apply_move_block_intents_system,
    resolve_move_intents_system,
)
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_start_patrol_moves_system_emits_move_intent_for_autonomous_entity() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(world, Position(1, 0), Patrol("right"))

    start_patrol_moves_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(entity_id, Position(2, 0))]
    assert world.resources.get(PatrolMoveState).pending == {entity_id: PatrolMove(1)}


def test_start_patrol_moves_system_moves_multiple_steps_one_tile_at_a_time() -> None:
    world = make_world(width=5, height=1)
    entity_id = add_entity(world, Position(1, 0), Patrol("right", speed=2))

    start_patrol_moves_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(entity_id, Position(2, 0))]
    assert world.resources.get(PatrolMoveState).pending == {entity_id: PatrolMove(2)}

    world.intents.clear()
    world.messages.emit(MoveSucceeded(entity_id, Position(1, 0), Position(2, 0)))

    continue_patrol_moves_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(entity_id, Position(3, 0))]
    assert world.resources.get(PatrolMoveState).pending == {entity_id: PatrolMove(1)}


def test_start_patrol_moves_system_reverses_mover_when_blocked() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(
        world,
        Position(1, 0),
        Patrol("right"),
        Blocking(),
    )
    add_entity(world, Position(2, 0), Body())

    start_patrol_moves_system(world)
    block_move_intents_system(world)
    apply_move_block_intents_system(world)
    resolve_move_intents_system(world)
    bounce_blocked_patrols_system(world)

    assert world.get(entity_id, Patrol) == Patrol("left")
    assert world.resources.get(PatrolMoveState).pending == {}


def test_start_patrol_moves_system_reverses_mover_at_grid_boundary() -> None:
    world = make_world(width=2, height=1)
    entity_id = add_entity(world, Position(1, 0), Patrol("right"))

    start_patrol_moves_system(world)
    resolve_move_intents_system(world)
    bounce_blocked_patrols_system(world)

    assert world.get(entity_id, Patrol) == Patrol("left")


def test_start_patrol_moves_system_allows_non_blocking_body_overlap() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(
        world,
        Position(1, 0),
        Patrol("right"),
        Body(),
    )
    add_entity(world, Position(2, 0), Body())

    start_patrol_moves_system(world)

    assert world.get(entity_id, Patrol) == Patrol("right")
    assert world.intents.get(MoveIntent) == [MoveIntent(entity_id, Position(2, 0))]


def test_start_patrol_moves_system_skips_entities_without_position_or_speed() -> None:
    world = make_world(width=4, height=1)
    missing_position_id = add_entity(world, None, Patrol("right"))
    stopped_id = add_entity(world, Position(1, 0), Patrol("right", speed=0))

    start_patrol_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(PatrolMoveState).pending == {}
    assert world.has(missing_position_id, Patrol)
    assert world.has(stopped_id, Patrol)


def test_patrol_continuation_finishes_and_ignores_removed_patrol() -> None:
    world = make_world(width=5, height=1)
    entity_id = add_entity(world, Position(1, 0), Patrol("right", speed=2))
    world.resources.get(PatrolMoveState).pending[entity_id] = PatrolMove(1)
    world.messages.emit(MoveSucceeded(entity_id, Position(1, 0), Position(2, 0)))

    continue_patrol_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(PatrolMoveState).pending == {}

    world.resources.get(PatrolMoveState).pending[entity_id] = PatrolMove(2)
    world.remove_component(entity_id, Patrol)
    world.messages.clear()
    world.messages.emit(MoveSucceeded(entity_id, Position(2, 0), Position(3, 0)))

    continue_patrol_moves_system(world)

    assert world.intents.get(MoveIntent) == []


def test_patrol_bounce_ignores_unknown_entities_and_duplicate_messages() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(world, Position(1, 0), Patrol("right"))
    world.messages.emit(MoveBlocked(999, Position(0, 0), Position(1, 0)))
    world.messages.emit(MoveBlocked(entity_id, Position(1, 0), Position(2, 0)))
    world.messages.emit(MoveBlocked(entity_id, Position(1, 0), Position(2, 0)))

    bounce_blocked_patrols_system(world)

    assert world.get(entity_id, Patrol) == Patrol("left")
