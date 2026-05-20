from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.systems import block_move_intents_system
from grid_universe.plugins.movement.messages import MoveBlocked
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.systems import (
    apply_move_block_intents_system,
    resolve_move_intents_system,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.systems import apply_position_resolve_intents_system
from grid_universe.plugins.push.components import Pushable
from grid_universe.plugins.push.systems import collect_push_intents_system
from tests.plugins.helpers import add_entity, make_world


def test_collect_push_intents_system_moves_pusher_and_pushable() -> None:
    world = make_world(width=4, height=1)
    pusher_id = add_entity(world, Position(0, 0))
    pushable_id = add_entity(world, Position(1, 0), Pushable())
    world.intents.emit(MoveIntent(pusher_id, Position(1, 0)))

    collect_push_intents_system(world)
    block_move_intents_system(world)
    apply_move_block_intents_system(world)
    resolve_move_intents_system(world)
    apply_position_resolve_intents_system(world)

    assert world.get(pusher_id, Position) == Position(1, 0)
    assert world.get(pushable_id, Position) == Position(2, 0)


def test_collect_push_intents_system_does_not_push_out_of_bounds_or_into_blocker() -> (
    None
):
    world = make_world(width=3, height=1)
    pusher_id = add_entity(world, Position(0, 0))
    pushable_id = add_entity(world, Position(1, 0), Pushable())
    add_entity(world, Position(2, 0), Blocking())
    world.intents.emit(MoveIntent(pusher_id, Position(1, 0)))

    collect_push_intents_system(world)
    apply_move_block_intents_system(world)
    resolve_move_intents_system(world)

    assert world.get(pusher_id, Position) == Position(0, 0)
    assert world.get(pushable_id, Position) == Position(1, 0)
    assert world.messages.get(MoveBlocked) == [
        MoveBlocked(pusher_id, Position(0, 0), Position(1, 0))
    ]


def test_collect_push_intents_system_wraps_destination_for_wraparound_movement() -> (
    None
):
    world = make_world(width=3, height=1, movement="wraparound")
    pusher_id = add_entity(world, Position(1, 0))
    pushable_id = add_entity(world, Position(2, 0), Pushable())
    world.intents.emit(MoveIntent(pusher_id, Position(2, 0)))

    collect_push_intents_system(world)
    block_move_intents_system(world)
    apply_move_block_intents_system(world)
    resolve_move_intents_system(world)
    apply_position_resolve_intents_system(world)

    assert world.get(pusher_id, Position) == Position(2, 0)
    assert world.get(pushable_id, Position) == Position(0, 0)


def test_collect_push_intents_system_ignores_missing_pusher_position() -> None:
    world = make_world(width=3, height=1)
    pusher_id = add_entity(world, None)
    pushable_id = add_entity(world, Position(1, 0), Pushable())
    world.intents.emit(MoveIntent(pusher_id, Position(1, 0)))

    collect_push_intents_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(pusher_id, Position(1, 0))]
    assert world.get(pushable_id, Position) == Position(1, 0)
