from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.intents import RemoveBlockingIntent
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.blocking.systems import (
    block_move_intents_system,
    rebuild_occupancy_index_system,
    remove_blocking_system,
)
from grid_universe.plugins.movement.intents import BlockMoveIntent, MoveIntent
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_remove_blocking_system_removes_blocking_components() -> None:
    world = make_world()
    entity_id = add_entity(world, None, Blocking())
    world.intents.emit(RemoveBlockingIntent(entity_id))

    remove_blocking_system(world)

    assert world.get(entity_id, Blocking) is None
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


def test_rebuild_occupancy_index_system_indexes_blockers_and_bodies() -> None:
    world = make_world()
    blocker_id = add_entity(world, Position(1, 0), Blocking())
    body_id = add_entity(world, Position(2, 0), Body())

    rebuild_occupancy_index_system(world)

    occupancy = world.resources.get(OccupancyIndex)
    assert occupancy.blockers_by_position == {Position(1, 0): {blocker_id}}
    assert occupancy.bodies_by_position == {Position(2, 0): {body_id}}
    assert occupancy.blocking_entity_ids == {blocker_id}
