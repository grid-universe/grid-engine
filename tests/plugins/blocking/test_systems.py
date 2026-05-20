from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.intents import RemoveBlockingIntent
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.blocking.systems import (
    block_move_intents_system,
    remove_occupancy_for_removed_entities_system,
    rebuild_occupancy_index_system,
    remove_blocking_system,
    sync_occupancy_index_system,
)
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.movement.intents import BlockMoveIntent, MoveIntent
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.messages import PositionChanged
from tests.plugins.helpers import add_entity, make_world


def test_remove_blocking_system_removes_blocking_components() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 0), Blocking())
    rebuild_occupancy_index_system(world)
    world.intents.emit(RemoveBlockingIntent(entity_id))

    remove_blocking_system(world)
    world.commands.apply()

    assert world.get(entity_id, Blocking) is None
    assert world.resources.get(OccupancyIndex).blockers_by_position == {}
    assert world.resources.get(OccupancyIndex).blocking_entity_ids == set()
    assert world.intents.get(RemoveBlockingIntent) == []


def test_block_move_intents_system_emits_movement_block_intents() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(0, 0))
    add_entity(world, Position(1, 0), Blocking())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))

    block_move_intents_system(world)

    assert world.intents.get(BlockMoveIntent) == [
        BlockMoveIntent(entity_id, Position(1, 0))
    ]


def test_block_move_intents_system_resolves_contested_destination_by_position() -> None:
    world = make_world(width=3, height=1)
    right_id = add_entity(world, Position(2, 0), Blocking(), Body())
    left_id = add_entity(world, Position(0, 0), Blocking(), Body())
    world.intents.emit(MoveIntent(right_id, Position(1, 0)))
    world.intents.emit(MoveIntent(left_id, Position(1, 0)))

    block_move_intents_system(world)

    assert world.intents.get(BlockMoveIntent) == [
        BlockMoveIntent(right_id, Position(1, 0))
    ]


def test_block_move_intents_system_blocks_position_swaps() -> None:
    world = make_world(width=2, height=1)
    entity_id = add_entity(world, Position(0, 0), Body())
    box_id = add_entity(world, Position(1, 0), Blocking(), Body())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))
    world.intents.emit(MoveIntent(box_id, Position(0, 0)))

    block_move_intents_system(world)

    assert set(world.intents.get(BlockMoveIntent)) == {
        BlockMoveIntent(entity_id, Position(1, 0)),
        BlockMoveIntent(box_id, Position(0, 0)),
    }


def test_block_move_intents_system_does_not_ignore_blocked_movers() -> None:
    world = make_world(width=3, height=1)
    entity_id = add_entity(world, Position(0, 0))
    box_id = add_entity(world, Position(1, 0), Blocking(), Body())
    add_entity(world, Position(2, 0), Blocking())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))
    world.intents.emit(MoveIntent(box_id, Position(2, 0)))

    block_move_intents_system(world)

    assert world.intents.get(BlockMoveIntent) == [
        BlockMoveIntent(entity_id, Position(1, 0)),
        BlockMoveIntent(box_id, Position(2, 0)),
    ]


def test_block_move_intents_system_does_not_ignore_out_of_bounds_movers() -> None:
    world = make_world(width=2, height=1)
    entity_id = add_entity(world, Position(0, 0))
    box_id = add_entity(world, Position(1, 0), Blocking(), Body())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))
    world.intents.emit(MoveIntent(box_id, Position(2, 0)))

    block_move_intents_system(world)

    assert set(world.intents.get(BlockMoveIntent)) == {
        BlockMoveIntent(entity_id, Position(1, 0)),
        BlockMoveIntent(box_id, Position(2, 0)),
    }


def test_block_move_intents_system_does_not_ignore_mover_blocked_by_body() -> None:
    world = make_world(width=3, height=1)
    entity_id = add_entity(world, Position(0, 0))
    box_id = add_entity(world, Position(1, 0), Blocking(), Body())
    add_entity(world, Position(2, 0), Body())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))
    world.intents.emit(MoveIntent(box_id, Position(2, 0)))

    block_move_intents_system(world)

    assert set(world.intents.get(BlockMoveIntent)) == {
        BlockMoveIntent(entity_id, Position(1, 0)),
        BlockMoveIntent(box_id, Position(2, 0)),
    }


def test_block_move_intents_system_propagates_blocked_vacate_chains() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(world, Position(0, 0))
    first_box_id = add_entity(world, Position(1, 0), Blocking(), Body())
    second_box_id = add_entity(world, Position(2, 0), Blocking(), Body())
    add_entity(world, Position(3, 0), Blocking())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))
    world.intents.emit(MoveIntent(first_box_id, Position(2, 0)))
    world.intents.emit(MoveIntent(second_box_id, Position(3, 0)))

    block_move_intents_system(world)

    assert set(world.intents.get(BlockMoveIntent)) == {
        BlockMoveIntent(entity_id, Position(1, 0)),
        BlockMoveIntent(first_box_id, Position(2, 0)),
        BlockMoveIntent(second_box_id, Position(3, 0)),
    }


def test_block_move_intents_system_propagates_blocked_contest_winner() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(world, Position(0, 0))
    winner_id = add_entity(world, Position(1, 0), Blocking(), Body())
    add_entity(world, Position(2, 0), Body())
    loser_id = add_entity(world, Position(3, 0), Blocking(), Body())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))
    world.intents.emit(MoveIntent(winner_id, Position(2, 0)))
    world.intents.emit(MoveIntent(loser_id, Position(2, 0)))

    block_move_intents_system(world)

    assert set(world.intents.get(BlockMoveIntent)) == {
        BlockMoveIntent(entity_id, Position(1, 0)),
        BlockMoveIntent(winner_id, Position(2, 0)),
        BlockMoveIntent(loser_id, Position(2, 0)),
    }


def test_block_move_intents_system_uses_top_to_bottom_priority() -> None:
    world = make_world(width=1, height=3)
    bottom_id = add_entity(world, Position(0, 2), Blocking(), Body())
    top_id = add_entity(world, Position(0, 0), Blocking(), Body())
    world.intents.emit(MoveIntent(bottom_id, Position(0, 1)))
    world.intents.emit(MoveIntent(top_id, Position(0, 1)))

    block_move_intents_system(world)

    assert world.intents.get(BlockMoveIntent) == [
        BlockMoveIntent(bottom_id, Position(0, 1))
    ]


def test_block_move_intents_system_uses_entity_id_only_for_same_position_ties() -> None:
    world = make_world(width=3, height=1)
    later_id = add_entity(world, Position(0, 0), Blocking(), Body(), entity_id=2)
    earlier_id = add_entity(world, Position(0, 0), Blocking(), Body(), entity_id=1)
    world.intents.emit(MoveIntent(later_id, Position(1, 0)))
    world.intents.emit(MoveIntent(earlier_id, Position(1, 0)))

    block_move_intents_system(world)

    assert world.intents.get(BlockMoveIntent) == [
        BlockMoveIntent(later_id, Position(1, 0))
    ]


def test_block_move_intents_system_handles_multiple_intents_for_same_entity() -> None:
    world = make_world(width=3, height=1)
    entity_id = add_entity(world, Position(0, 0))
    box_id = add_entity(world, Position(1, 0), Blocking(), Body())
    add_entity(world, Position(2, 0), Blocking())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))
    world.intents.emit(MoveIntent(box_id, Position(2, 0)))
    world.intents.emit(MoveIntent(box_id, Position(0, 0)))

    block_move_intents_system(world)

    assert set(world.intents.get(BlockMoveIntent)) == {
        BlockMoveIntent(entity_id, Position(1, 0)),
        BlockMoveIntent(box_id, Position(2, 0)),
        BlockMoveIntent(box_id, Position(0, 0)),
    }


def test_rebuild_occupancy_index_system_indexes_blockers_and_bodies() -> None:
    world = make_world()
    blocker_id = add_entity(world, Position(1, 0), Blocking())
    body_id = add_entity(world, Position(2, 0), Body())

    rebuild_occupancy_index_system(world)

    occupancy = world.resources.get(OccupancyIndex)
    assert occupancy.blockers_by_position == {Position(1, 0): {blocker_id}}
    assert occupancy.bodies_by_position == {Position(2, 0): {body_id}}
    assert occupancy.blocking_entity_ids == {blocker_id}


def test_sync_occupancy_index_system_updates_positions_from_messages() -> None:
    world = make_world()
    blocker_id = add_entity(world, Position(1, 0), Blocking())
    body_id = add_entity(world, Position(1, 0), Body())
    rebuild_occupancy_index_system(world)
    world.messages.emit(PositionChanged(blocker_id, Position(1, 0), Position(2, 0)))
    world.messages.emit(PositionChanged(body_id, Position(1, 0), Position(2, 0)))

    sync_occupancy_index_system(world)

    occupancy = world.resources.get(OccupancyIndex)
    assert occupancy.blockers_by_position == {Position(2, 0): {blocker_id}}
    assert occupancy.bodies_by_position == {Position(2, 0): {body_id}}
    assert occupancy.blocking_entity_ids == {blocker_id}


def test_remove_occupancy_for_removed_entities_system_removes_index_entries() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 0), Blocking(), Body())
    rebuild_occupancy_index_system(world)
    world.intents.emit(RemoveEntityIntent(entity_id))

    remove_occupancy_for_removed_entities_system(world)

    occupancy = world.resources.get(OccupancyIndex)
    assert occupancy.blockers_by_position == {}
    assert occupancy.bodies_by_position == {}
    assert occupancy.blocking_entity_ids == set()
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(entity_id)]
